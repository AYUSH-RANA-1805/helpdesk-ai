"""Compare traditional text-classification algorithms with cross-validation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, make_scorer, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from helpdesk_ai.config import settings
from helpdesk_ai.ml.data import load_ticket_data


def compare_models(dataset_path: Path, target: str = "category") -> dict[str, Any]:
    """Evaluate several classifiers using identical folds and macro metrics."""
    frame = load_ticket_data(dataset_path)
    classifiers = {
        "logistic_regression": LogisticRegression(max_iter=1_000, class_weight="balanced"),
        "complement_naive_bayes": ComplementNB(),
        "linear_svc": LinearSVC(class_weight="balanced"),
        "random_forest": RandomForestClassifier(
            n_estimators=200,
            class_weight="balanced",
            random_state=42,
        ),
    }
    folds = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    scoring = {
        "accuracy": "accuracy",
        "precision_macro": make_scorer(precision_score, average="macro", zero_division=0),
        "recall_macro": make_scorer(recall_score, average="macro", zero_division=0),
        "f1_macro": make_scorer(f1_score, average="macro", zero_division=0),
    }
    results: dict[str, Any] = {}

    for name, classifier in classifiers.items():
        pipeline = Pipeline(
            [
                ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
                ("classifier", classifier),
            ]
        )
        scores = cross_validate(
            pipeline,
            frame["text"],
            frame[target],
            cv=folds,
            scoring=scoring,
        )
        results[name] = {
            metric.removeprefix("test_"): round(float(values.mean()), 4)
            for metric, values in scores.items()
            if metric.startswith("test_")
        }

    return dict(sorted(results.items(), key=lambda item: item[1]["f1_macro"], reverse=True))


def main() -> None:
    """Run and persist the traditional-model comparison."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=settings.dataset_path)
    parser.add_argument(
        "--target", choices=("category", "priority", "sentiment"), default="category"
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/generated/model-comparison.json")
    )
    args = parser.parse_args()

    results = compare_models(args.data, args.target)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
