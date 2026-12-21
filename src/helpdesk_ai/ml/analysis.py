"""Generate a reproducible exploratory data analysis report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt

from helpdesk_ai.config import settings
from helpdesk_ai.ml.data import load_ticket_data


def analyze_dataset(dataset_path: Path, output_dir: Path) -> dict[str, object]:
    """Calculate dataset statistics and save class-distribution charts."""
    frame = load_ticket_data(dataset_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    frame = frame.assign(text_length=frame["text"].str.len())

    summary: dict[str, object] = {
        "rows": len(frame),
        "duplicate_texts": int(frame["text"].duplicated().sum()),
        "text_length": {
            "minimum": int(frame["text_length"].min()),
            "median": float(frame["text_length"].median()),
            "mean": round(float(frame["text_length"].mean()), 2),
            "maximum": int(frame["text_length"].max()),
        },
        "class_counts": {
            target: frame[target].value_counts().sort_index().to_dict()
            for target in ("category", "priority", "sentiment")
        },
    }

    figure, axes = plt.subplots(1, 3, figsize=(15, 5))
    for axis, target in zip(axes, ("category", "priority", "sentiment"), strict=True):
        counts = frame[target].value_counts().sort_values(ascending=False)
        counts.plot(kind="bar", ax=axis, color="#6f9e3d")
        axis.set_title(f"{target.title()} distribution")
        axis.set_xlabel("")
        axis.set_ylabel("Tickets")
        axis.tick_params(axis="x", rotation=35)
    figure.tight_layout()
    figure.savefig(output_dir / "class-distributions.png", dpi=160)
    plt.close(figure)

    (output_dir / "eda-summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    return summary


def main() -> None:
    """Run EDA with configurable input and output paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=settings.dataset_path)
    parser.add_argument("--output", type=Path, default=Path("reports/generated"))
    args = parser.parse_args()
    summary = analyze_dataset(args.data, args.output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
