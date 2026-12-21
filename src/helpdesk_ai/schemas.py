"""Validated API request and response schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PredictionSchema(BaseModel):
    """One public model prediction."""

    label: str
    confidence: float = Field(ge=0, le=1)
    probabilities: dict[str, float]


class TicketCreate(BaseModel):
    """Payload accepted when a customer creates a ticket."""

    text: str = Field(min_length=5, max_length=5_000)


class TicketResponse(BaseModel):
    """Ticket data returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    status: str
    category: str
    priority: str
    sentiment: str
    suggested_response: str
    related_document: str | None
    model_version: str
    created_at: datetime
    predictions: dict[str, PredictionSchema]


class TicketStatusUpdate(BaseModel):
    """Allowed ticket workflow status change."""

    status: str = Field(pattern="^(open|in_progress|resolved|closed)$")


class AssistantRequest(BaseModel):
    """A support employee's question to the assistant."""

    question: str = Field(min_length=3, max_length=2_000)


class AssistantResponse(BaseModel):
    """A grounded assistant answer and its tool trace."""

    answer: str
    tools_used: list[str]
    sources: list[str]


class HealthResponse(BaseModel):
    """Application health and model readiness."""

    status: str
    model_ready: bool
    model_version: str


class ModelMetricsResponse(BaseModel):
    """Training metadata exposed for learning and observability."""

    model_version: str
    trained_at: str
    dataset_rows: int
    metrics: dict[str, object]
