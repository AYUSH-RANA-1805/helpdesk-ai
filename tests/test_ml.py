"""Tests for model training and inference."""

from pathlib import Path

import pytest

from helpdesk_ai.ml.predictor import TicketPredictor
from helpdesk_ai.ml.train import TARGETS, train_models


@pytest.fixture(scope="module")
def trained_predictor(tmp_path_factory: pytest.TempPathFactory) -> TicketPredictor:
    output = tmp_path_factory.mktemp("models")
    metadata = train_models(Path("data/tickets.csv"), output)
    assert set(metadata["metrics"]) == set(TARGETS)

    predictor = TicketPredictor(output)
    predictor.load()
    return predictor


def test_predictor_returns_all_targets(trained_predictor: TicketPredictor) -> None:
    analysis = trained_predictor.predict("Our production server is down and users cannot work")

    assert analysis.category.label in {
        "account",
        "billing",
        "feature_request",
        "security",
        "technical",
    }
    assert analysis.priority.label in {"high", "medium", "low"}
    assert analysis.sentiment.label in {"angry", "frustrated", "neutral", "positive"}
    assert 0 <= analysis.category.confidence <= 1
    assert pytest.approx(sum(analysis.category.probabilities.values()), abs=0.001) == 1


def test_predictor_rejects_empty_text(trained_predictor: TicketPredictor) -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        trained_predictor.predict("   ")
