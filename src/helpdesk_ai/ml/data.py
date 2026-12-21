"""Dataset loading and validation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {"ticket_id", "text", "category", "priority", "sentiment"}


def load_ticket_data(path: Path | str) -> pd.DataFrame:
    """Load a ticket CSV and validate the columns and values required for training."""
    dataset_path = Path(path)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Ticket dataset not found: {dataset_path}")

    frame = pd.read_csv(dataset_path)
    missing_columns = REQUIRED_COLUMNS.difference(frame.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing}")

    if frame.empty:
        raise ValueError("Ticket dataset must contain at least one row.")

    frame = frame.copy()
    frame["text"] = frame["text"].fillna("").astype(str).str.strip()
    if (frame["text"] == "").any():
        raise ValueError("Every ticket must contain non-empty text.")

    for target in ("category", "priority", "sentiment"):
        frame[target] = frame[target].fillna("").astype(str).str.strip().str.lower()
        if (frame[target] == "").any():
            raise ValueError(f"Every ticket must contain a {target} label.")
        if frame[target].nunique() < 2:
            raise ValueError(f"The {target} target must contain at least two classes.")

    return frame
