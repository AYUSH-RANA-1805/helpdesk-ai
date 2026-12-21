"""Tests for retrieval and grounded response generation."""

from pathlib import Path

from helpdesk_ai.domain import Prediction, TicketAnalysis
from helpdesk_ai.rag.retriever import KnowledgeRetriever
from helpdesk_ai.responses import generate_suggested_response


def test_refund_query_retrieves_refund_policy() -> None:
    retriever = KnowledgeRetriever(Path("docs/knowledge_base"))

    results = retriever.search("How long does a customer have to request a refund?")

    assert results
    assert results[0].source == "refund-policy.md"
    assert results[0].score > 0


def test_response_uses_analysis_and_document() -> None:
    analysis = TicketAnalysis(
        category=Prediction("billing", 0.9),
        priority=Prediction("high", 0.8),
        sentiment=Prediction("frustrated", 0.7),
    )
    document = KnowledgeRetriever(Path("docs/knowledge_base")).search("subscription inactive")[0]

    response = generate_suggested_response(analysis, document)

    assert "billing" in response.lower()
    assert "frustrating" in response.lower()
    assert "high priority" in response.lower()
    assert document.title in response
