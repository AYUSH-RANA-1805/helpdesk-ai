"""Load trained models and produce structured ticket predictions."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib

from helpdesk_ai.config import settings
from helpdesk_ai.domain import Prediction, TicketAnalysis


class TicketPredictor:
    """Inference wrapper around the three trained text classifiers."""

    def __init__(self, model_dir: Path | None = None) -> None:
        self.model_dir = model_dir or settings.model_dir
        self.bundle: dict[str, Any] | None = None

    @property
    def model_path(self) -> Path:
        """Return the expected model artifact path."""
        return self.model_dir / "ticket_models.joblib"

    @property
    def is_ready(self) -> bool:
        """Report whether a model bundle has been loaded."""
        return self.bundle is not None

    @property
    def model_version(self) -> str:
        """Return the loaded model version or a clear unavailable marker."""
        if self.bundle is None:
            return "unavailable"
        return str(self.bundle["model_version"])

    def load(self) -> None:
        """Load the serialized model bundle from disk."""
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model artifact not found at {self.model_path}. Run `helpdesk-train` first."
            )
        self.bundle = joblib.load(self.model_path)

    def ensure_loaded(self) -> None:
        """Load existing models or train them from the configured dataset."""
        if self.bundle is not None:
            return
        if not self.model_path.exists():
            from helpdesk_ai.ml.train import train_models

            train_models(settings.dataset_path, self.model_dir)
        self.load()

    def _predict_target(self, target: str, text: str) -> Prediction:
        if self.bundle is None:
            raise RuntimeError("Prediction requested before models were loaded.")

        model = self.bundle["models"][target]
        labels = [str(label) for label in model.classes_]
        probability_values = model.predict_proba([text])[0]
        probabilities = {
            label: round(float(probability), 4)
            for label, probability in zip(labels, probability_values, strict=True)
        }
        label = max(probabilities, key=probabilities.get)  # type: ignore[arg-type]
        return Prediction(
            label=label,
            confidence=probabilities[label],
            probabilities=probabilities,
        )

    def predict(self, text: str) -> TicketAnalysis:
        """Predict category, priority, and sentiment for one ticket."""
        cleaned_text = text.strip()
        if not cleaned_text:
            raise ValueError("Ticket text must not be empty.")

        self.ensure_loaded()
        return TicketAnalysis(
            category=self._predict_target("category", cleaned_text),
            priority=self._predict_target("priority", cleaned_text),
            sentiment=self._predict_target("sentiment", cleaned_text),
        )
