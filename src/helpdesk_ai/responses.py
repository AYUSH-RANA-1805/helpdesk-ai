"""Generate safe, deterministic response suggestions without an external API key."""

from __future__ import annotations

from helpdesk_ai.domain import RetrievedDocument, TicketAnalysis

CATEGORY_OPENERS = {
    "billing": "I can help investigate the billing issue.",
    "technical": "I’m sorry the product is not working as expected.",
    "account": "I can help restore or update your account access.",
    "feature_request": "Thank you for sharing this product suggestion.",
    "security": "Thank you for reporting this potential security issue.",
}


def generate_suggested_response(
    analysis: TicketAnalysis,
    document: RetrievedDocument | None,
) -> str:
    """Create a grounded response draft from predictions and retrieved documentation."""
    opener = CATEGORY_OPENERS.get(
        analysis.category.label,
        "Thank you for contacting the support team.",
    )
    urgency = (
        " We have marked this as high priority for prompt review."
        if analysis.priority.label == "high"
        else ""
    )
    empathy = (
        " I understand how frustrating this must be."
        if analysis.sentiment.label in {"angry", "frustrated"}
        else ""
    )
    grounding = ""
    if document is not None:
        grounding = (
            f" The relevant guide is “{document.title}”; "
            "its recommended steps are included for the support agent."
        )
    return f"{opener}{empathy}{urgency}{grounding}".strip()
