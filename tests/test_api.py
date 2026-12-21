"""End-to-end API tests."""

from fastapi.testclient import TestClient


def test_health_and_index(client: TestClient) -> None:
    health = client.get("/health")
    index = client.get("/")

    assert health.status_code == 200
    assert health.json()["status"] == "healthy"
    assert index.status_code == 200
    assert "HelpDesk AI" in index.text


def test_ticket_lifecycle_and_assistant(client: TestClient) -> None:
    created = client.post(
        "/api/tickets",
        json={"text": "Our production server is down and all customers are blocked"},
    )

    assert created.status_code == 201
    ticket = created.json()
    assert ticket["id"] == 1
    assert set(ticket["predictions"]) == {"category", "priority", "sentiment"}
    assert ticket["model_version"] == "1.0.0"

    fetched = client.get("/api/tickets/1")
    assert fetched.status_code == 200
    assert fetched.json()["text"] == ticket["text"]

    updated = client.patch("/api/tickets/1/status", json={"status": "in_progress"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "in_progress"

    explanation = client.post(
        "/api/assistant",
        json={"question": "Why was ticket #1 assigned this priority?"},
    )
    assert explanation.status_code == 200
    assert "get_prediction" in explanation.json()["tools_used"]
    assert "ticket:1" in explanation.json()["sources"]

    statistics = client.post(
        "/api/assistant",
        json={"question": "How many tickets are there?"},
    )
    assert statistics.status_code == 200
    assert "There are 1 tickets" in statistics.json()["answer"]


def test_document_question_and_validation(client: TestClient) -> None:
    answer = client.post(
        "/api/assistant",
        json={"question": "How do I troubleshoot subscription activation?"},
    )
    invalid = client.post("/api/tickets", json={"text": "x"})
    missing = client.get("/api/tickets/999")

    assert answer.status_code == 200
    assert "search_docs" in answer.json()["tools_used"]
    assert answer.json()["sources"]
    assert invalid.status_code == 422
    assert missing.status_code == 404


def test_metrics_endpoints(client: TestClient) -> None:
    model_metrics = client.get("/api/model-metrics")
    prometheus_metrics = client.get("/metrics")

    assert model_metrics.status_code == 200
    assert set(model_metrics.json()["metrics"]) == {"category", "priority", "sentiment"}
    assert prometheus_metrics.status_code == 200
    assert "helpdesk_http_requests_total" in prometheus_metrics.text
