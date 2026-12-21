"""Core domain types shared across the application."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Prediction:
    """One model prediction and its confidence score."""

    label: str
    confidence: float
    probabilities: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class TicketAnalysis:
    """All predictions produced for a support ticket."""

    category: Prediction
    priority: Prediction
    sentiment: Prediction


@dataclass(frozen=True)
class RetrievedDocument:
    """A knowledge-base result returned by semantic retrieval."""

    title: str
    source: str
    content: str
    score: float
