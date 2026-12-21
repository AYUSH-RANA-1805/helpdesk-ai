"""Tests for EDA, algorithm comparison, and experiment tracking."""

import json
from pathlib import Path

from helpdesk_ai.ml.analysis import analyze_dataset
from helpdesk_ai.ml.experiments import compare_models
from helpdesk_ai.tracking import record_experiment


def test_analysis_generates_summary_and_chart(tmp_path: Path) -> None:
    summary = analyze_dataset(Path("data/tickets.csv"), tmp_path)

    assert summary["rows"] == 60
    assert summary["duplicate_texts"] == 0
    assert (tmp_path / "eda-summary.json").exists()
    assert (tmp_path / "class-distributions.png").stat().st_size > 0


def test_algorithm_comparison_reports_macro_metrics() -> None:
    results = compare_models(Path("data/tickets.csv"), target="category")

    assert set(results) == {
        "logistic_regression",
        "complement_naive_bayes",
        "linear_svc",
        "random_forest",
    }
    assert all(0 <= result["f1_macro"] <= 1 for result in results.values())


def test_local_experiment_tracking(tmp_path: Path) -> None:
    output = tmp_path / "experiments.jsonl"
    record_experiment(
        name="test-run",
        parameters={"model": "example"},
        metrics={"accuracy": 0.75},
        output_path=output,
    )

    record = json.loads(output.read_text(encoding="utf-8").strip())
    assert record["name"] == "test-run"
    assert record["metrics"]["accuracy"] == 0.75
