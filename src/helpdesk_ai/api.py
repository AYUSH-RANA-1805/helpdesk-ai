"""FastAPI application for HelpDesk AI."""

from __future__ import annotations

import json
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import select
from sqlalchemy.orm import Session

from helpdesk_ai.config import settings
from helpdesk_ai.database import PredictionRecord, Ticket, get_session, init_database
from helpdesk_ai.domain import Prediction, TicketAnalysis
from helpdesk_ai.ml.predictor import TicketPredictor
from helpdesk_ai.monitoring import HTTP_LATENCY, HTTP_REQUESTS, PREDICTIONS
from helpdesk_ai.rag.agent import answer_employee_question
from helpdesk_ai.rag.retriever import KnowledgeRetriever
from helpdesk_ai.responses import generate_suggested_response
from helpdesk_ai.schemas import (
    AssistantRequest,
    AssistantResponse,
    HealthResponse,
    ModelMetricsResponse,
    PredictionSchema,
    TicketCreate,
    TicketResponse,
    TicketStatusUpdate,
)

predictor = TicketPredictor()
retriever = KnowledgeRetriever()
STATIC_DIR = Path(__file__).parent / "static"
SessionDependency = Annotated[Session, Depends(get_session)]
TicketLimit = Annotated[int, Query(ge=1, le=200)]


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Initialize persistence, models, and retrieval once per application process."""
    init_database()
    predictor.ensure_loaded()
    retriever.load()
    yield


app = FastAPI(
    title="HelpDesk AI",
    version="1.0.0",
    description="Ticket classification, grounded responses, retrieval, and employee tools.",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def observe_request(request: Request, call_next):  # type: ignore[no-untyped-def]
    """Record request count and latency without exposing high-cardinality query values."""
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    path = getattr(route, "path", request.url.path)
    HTTP_REQUESTS.labels(request.method, path, str(response.status_code)).inc()
    HTTP_LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
    return response


def _prediction_map(ticket: Ticket) -> dict[str, PredictionSchema]:
    return {
        prediction.target: PredictionSchema(
            label=prediction.label,
            confidence=prediction.confidence,
            probabilities=json.loads(prediction.probabilities_json),
        )
        for prediction in ticket.predictions
    }


def _ticket_response(ticket: Ticket) -> TicketResponse:
    return TicketResponse(
        id=ticket.id,
        text=ticket.text,
        status=ticket.status,
        category=ticket.category,
        priority=ticket.priority,
        sentiment=ticket.sentiment,
        suggested_response=ticket.suggested_response,
        related_document=ticket.related_document,
        model_version=ticket.model_version,
        created_at=ticket.created_at,
        predictions=_prediction_map(ticket),
    )


def _prediction_items(analysis: TicketAnalysis) -> tuple[tuple[str, Prediction], ...]:
    return (
        ("category", analysis.category),
        ("priority", analysis.priority),
        ("sentiment", analysis.sentiment),
    )


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Serve the zero-build browser interface."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", response_model=HealthResponse, tags=["operations"])
def health() -> HealthResponse:
    """Report application and model readiness."""
    return HealthResponse(
        status="healthy" if predictor.is_ready and retriever.is_ready else "degraded",
        model_ready=predictor.is_ready,
        model_version=predictor.model_version,
    )


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    """Expose Prometheus metrics."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/api/model-metrics", response_model=ModelMetricsResponse, tags=["models"])
def model_metrics() -> ModelMetricsResponse:
    """Return evaluation metadata for the active model bundle."""
    metrics_path = settings.model_dir / "metrics.json"
    if not metrics_path.exists():
        raise HTTPException(status_code=503, detail="Model metrics are not available.")
    return ModelMetricsResponse.model_validate_json(metrics_path.read_text(encoding="utf-8"))


@app.post("/api/tickets", response_model=TicketResponse, status_code=201, tags=["tickets"])
def create_ticket(payload: TicketCreate, session: SessionDependency) -> TicketResponse:
    """Analyze, ground, and persist a new support ticket."""
    analysis = predictor.predict(payload.text)
    documents = retriever.search(payload.text, limit=1)
    related_document = documents[0] if documents else None
    response = generate_suggested_response(analysis, related_document)

    ticket = Ticket(
        text=payload.text.strip(),
        category=analysis.category.label,
        priority=analysis.priority.label,
        sentiment=analysis.sentiment.label,
        suggested_response=response,
        related_document=related_document.source if related_document else None,
        model_version=predictor.model_version,
    )
    for target, prediction in _prediction_items(analysis):
        PREDICTIONS.labels(target, prediction.label).inc()
        ticket.predictions.append(
            PredictionRecord(
                target=target,
                label=prediction.label,
                confidence=prediction.confidence,
                probabilities_json=json.dumps(prediction.probabilities),
            )
        )

    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return _ticket_response(ticket)


@app.get("/api/tickets", response_model=list[TicketResponse], tags=["tickets"])
def list_tickets(
    session: SessionDependency,
    limit: TicketLimit = 50,
) -> list[TicketResponse]:
    """List recent tickets, newest first."""
    tickets = session.scalars(select(Ticket).order_by(Ticket.id.desc()).limit(limit)).all()
    return [_ticket_response(ticket) for ticket in tickets]


@app.get("/api/tickets/{ticket_id}", response_model=TicketResponse, tags=["tickets"])
def get_ticket(ticket_id: int, session: SessionDependency) -> TicketResponse:
    """Fetch one ticket by identifier."""
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return _ticket_response(ticket)


@app.patch("/api/tickets/{ticket_id}/status", response_model=TicketResponse, tags=["tickets"])
def update_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    session: SessionDependency,
) -> TicketResponse:
    """Move a ticket through the controlled support workflow."""
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")
    ticket.status = payload.status
    session.commit()
    session.refresh(ticket)
    return _ticket_response(ticket)


@app.post("/api/assistant", response_model=AssistantResponse, tags=["assistant"])
def ask_assistant(
    payload: AssistantRequest,
    session: SessionDependency,
) -> AssistantResponse:
    """Answer an employee question using controlled database and retrieval tools."""
    return answer_employee_question(payload.question, session, retriever)


def run() -> None:
    """Run the development server from the installed console command."""
    uvicorn.run("helpdesk_ai.api:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    run()
