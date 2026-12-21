"""Train and evaluate ticket classification models."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

from helpdesk_ai.config import settings
from helpdesk_ai.ml.data import load_ticket_data
from helpdesk_ai.tracking import record_experiment

TARGETS = ("category", "priority", "sentiment")
RANDOM_STATE = 42


def build_pipeline(include_character_features: bool = False) -> Pipeline:
    """Build TF-IDF features and a logistic-regression text classifier."""
    feature_extractors = [
        (
            "word_tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                sublinear_tf=True,
                strip_accents="unicode",
            ),
        )
    ]
    if include_character_features:
        feature_extractors.append(
            (
                "character_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    lowercase=True,
                    min_df=2,
                    ngram_range=(3, 5),
                    sublinear_tf=True,
                ),
            )
        )

    return Pipeline(
        steps=[
            ("features", FeatureUnion(feature_extractors)),
            (
                "classifier",
                LogisticRegression(
                    alpha=0.5 if include_character_features else 1.0,
                    class_weight="balanced",
                    max_iter=1_000,
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def train_target(frame: pd.DataFrame, target: str) -> tuple[Pipeline, dict[str, Any]]:
    """Train one target model and return it with held-out evaluation metrics."""
    texts = frame["text"]
    labels = frame[target]
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        texts,
        labels,
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=labels,
    )

    pipeline = build_pipeline(include_character_features=target == "priority")
    pipeline.fit(train_texts, train_labels)
    predictions = pipeline.predict(test_texts)
    classes = sorted(labels.unique().tolist())

    metrics: dict[str, Any] = {
        "accuracy": round(float(accuracy_score(test_labels, predictions)), 4),
        "classification_report": classification_report(
            test_labels,
            predictions,
            labels=classes,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(test_labels, predictions, labels=classes).tolist(),
        "classes": classes,
        "training_rows": len(train_texts),
        "test_rows": len(test_texts),
    }

    pipeline.fit(texts, labels)
    return pipeline, metrics


def train_models(dataset_path: Path, output_dir: Path) -> dict[str, Any]:
    """Train all classifiers and persist a versioned model bundle and metrics."""
    frame = load_ticket_data(dataset_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    models: dict[str, Pipeline] = {}
    metrics: dict[str, Any] = {}
    for target in TARGETS:
        model, target_metrics = train_target(frame, target)
        models[target] = model
        metrics[target] = target_metrics

    trained_at = datetime.now(UTC).isoformat()
    bundle = {
        "model_version": "1.0.0",
        "trained_at": trained_at,
        "dataset_rows": len(frame),
        "models": models,
    }
    joblib.dump(bundle, output_dir / "ticket_models.joblib")

    metadata = {
        "model_version": bundle["model_version"],
        "trained_at": trained_at,
        "dataset": str(dataset_path),
        "dataset_rows": len(frame),
        "metrics": metrics,
    }
    (output_dir / "metrics.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    return metadata


def parse_args() -> argparse.Namespace:
    """Parse training command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=settings.dataset_path)
    parser.add_argument("--output", type=Path, default=settings.model_dir)
    return parser.parse_args()


def main() -> None:
    """Train all models and print a compact evaluation summary."""
    args = parse_args()
    metadata = train_models(args.data, args.output)
    record_experiment(
        name="tfidf-logistic-regression-v1",
        parameters={
            "dataset": str(args.data),
            "dataset_rows": metadata["dataset_rows"],
            "random_state": RANDOM_STATE,
        },
        metrics={
            f"{target}_accuracy": float(target_metrics["accuracy"])
            for target, target_metrics in metadata["metrics"].items()
        },
    )
    print(f"Trained model version {metadata['model_version']} on {metadata['dataset_rows']} rows")
    for target, target_metrics in metadata["metrics"].items():
        print(f"{target}: accuracy={target_metrics['accuracy']:.4f}")


if __name__ == "__main__":
    main()
