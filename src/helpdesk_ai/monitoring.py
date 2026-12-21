"""Prometheus metrics used by the API."""

from prometheus_client import Counter, Histogram

HTTP_REQUESTS = Counter(
    "helpdesk_http_requests_total",
    "Total HTTP requests handled by HelpDesk AI",
    labelnames=("method", "path", "status"),
)
HTTP_LATENCY = Histogram(
    "helpdesk_http_request_duration_seconds",
    "HTTP request duration in seconds",
    labelnames=("method", "path"),
)
PREDICTIONS = Counter(
    "helpdesk_predictions_total",
    "Ticket predictions by target and label",
    labelnames=("target", "label"),
)
