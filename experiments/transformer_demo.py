"""Compare a pretrained zero-shot Transformer with the trained baseline.

This downloads a public Hugging Face model on first use. Install the optional
dependencies with `python -m pip install -e ".[deep-learning]"`.
"""

from __future__ import annotations

import argparse

LABELS = ["billing", "technical", "account", "feature request", "security"]


def classify(text: str, model_name: str) -> dict[str, object]:
    """Classify ticket text with a pretrained zero-shot Transformer pipeline."""
    try:
        from transformers import pipeline
    except ImportError as error:
        raise RuntimeError(
            'Install optional dependencies with: pip install -e ".[deep-learning]"'
        ) from error

    classifier = pipeline("zero-shot-classification", model=model_name)
    result = classifier(text, candidate_labels=LABELS)
    return {
        "label": result["labels"][0],
        "confidence": round(float(result["scores"][0]), 4),
        "model": model_name,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", help="Ticket description to classify")
    parser.add_argument("--model", default="facebook/bart-large-mnli")
    args = parser.parse_args()
    print(classify(args.text, args.model))


if __name__ == "__main__":
    main()
