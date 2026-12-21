"""Local experiment tracking with optional MLflow mirroring."""

from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def record_experiment(
    name: str,
    parameters: dict[str, Any],
    metrics: dict[str, float],
    output_path: Path = Path("reports/generated/experiments.jsonl"),
) -> None:
    """Append a reproducible local record and optionally mirror it to MLflow."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "name": name,
        "recorded_at": datetime.now(UTC).isoformat(),
        "parameters": parameters,
        "metrics": metrics,
    }
    with output_path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record) + "\n")

    tracking_uri = os.getenv("HELPDESK_MLFLOW_TRACKING_URI")
    if tracking_uri:
        try:
            import mlflow
        except ImportError as error:
            raise RuntimeError('Install MLflow support with: pip install -e ".[mlops]"') from error
        mlflow.set_tracking_uri(tracking_uri)
        with mlflow.start_run(run_name=name):
            mlflow.log_params(parameters)
            mlflow.log_metrics(metrics)
