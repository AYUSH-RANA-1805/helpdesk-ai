"""Tests for ticket dataset validation."""

from pathlib import Path

import pandas as pd
import pytest

from helpdesk_ai.ml.data import load_ticket_data


def test_load_ticket_data() -> None:
    frame = load_ticket_data(Path("data/tickets.csv"))

    assert len(frame) == 60
    assert frame["category"].nunique() == 5
    assert set(frame["priority"]) == {"high", "medium", "low"}


def test_rejects_missing_columns(tmp_path: Path) -> None:
    path = tmp_path / "invalid.csv"
    pd.DataFrame({"text": ["Example"]}).to_csv(path, index=False)

    with pytest.raises(ValueError, match="missing required columns"):
        load_ticket_data(path)
