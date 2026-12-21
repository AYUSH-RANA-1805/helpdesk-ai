"""A transparent tool-using assistant for support employees."""

from __future__ import annotations

import re

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from helpdesk_ai.database import Ticket
from helpdesk_ai.rag.retriever import KnowledgeRetriever
from helpdesk_ai.schemas import AssistantResponse


def _ticket_id_from_question(question: str) -> int | None:
    match = re.search(r"ticket\s*#?\s*(\d+)", question, flags=re.IGNORECASE)
    return int(match.group(1)) if match else None


def answer_employee_question(
    question: str,
    session: Session,
    retriever: KnowledgeRetriever,
) -> AssistantResponse:
    """Choose controlled tools and return a grounded employee-facing answer."""
    normalized = question.lower()
    ticket_id = _ticket_id_from_question(question)

    if ticket_id is not None:
        ticket = session.get(Ticket, ticket_id)
        if ticket is None:
            return AssistantResponse(
                answer=f"Ticket #{ticket_id} was not found.",
                tools_used=["get_ticket"],
                sources=[],
            )

        if "why" in normalized and "priority" in normalized:
            priority_prediction = next(
                (
                    prediction
                    for prediction in ticket.predictions
                    if prediction.target == "priority"
                ),
                None,
            )
            confidence_text = (
                f" with {priority_prediction.confidence:.0%} confidence"
                if priority_prediction is not None
                else ""
            )
            return AssistantResponse(
                answer=(
                    f"Ticket #{ticket.id} was classified as {ticket.priority} priority"
                    f"{confidence_text}. Its predicted category is {ticket.category}, and the "
                    f"original issue was: “{ticket.text}”"
                ),
                tools_used=["get_ticket", "get_prediction"],
                sources=[f"ticket:{ticket.id}"],
            )

        return AssistantResponse(
            answer=(
                f"Ticket #{ticket.id} is {ticket.status}, {ticket.priority} priority, "
                "and categorized "
                f"as {ticket.category}. Suggested response: {ticket.suggested_response}"
            ),
            tools_used=["get_ticket"],
            sources=[f"ticket:{ticket.id}"],
        )

    if any(word in normalized for word in ("how many", "statistics", "summary", "count")):
        total = session.scalar(select(func.count()).select_from(Ticket)) or 0
        open_count = (
            session.scalar(select(func.count()).select_from(Ticket).where(Ticket.status == "open"))
            or 0
        )
        high_count = (
            session.scalar(
                select(func.count()).select_from(Ticket).where(Ticket.priority == "high")
            )
            or 0
        )
        return AssistantResponse(
            answer=f"There are {total} tickets: {open_count} open and {high_count} high priority.",
            tools_used=["ticket_statistics"],
            sources=["database:tickets"],
        )

    documents = retriever.search(question, limit=2)
    if not documents:
        return AssistantResponse(
            answer=(
                "I could not find a relevant internal guide. "
                "Please escalate the question to a support lead."
            ),
            tools_used=["search_docs"],
            sources=[],
        )

    top_document = documents[0]
    body = " ".join(
        line.strip()
        for line in top_document.content.splitlines()
        if line.strip() and not line.startswith("#")
    )
    return AssistantResponse(
        answer=f"According to {top_document.title}: {body[:700]}",
        tools_used=["search_docs"],
        sources=[document.source for document in documents],
    )
