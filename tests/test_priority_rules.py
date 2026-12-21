"""Regression tests for the introductory rule-based baseline."""

import pytest

from helpdesk_ai.priority_rules import predict_priority


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Our production server is down", "high"),
        ("I think my account was hacked", "high"),
        ("My subscription payment failed", "medium"),
        ("How can I change my profile picture?", "low"),
    ],
)
def test_predict_priority(text: str, expected: str) -> None:
    assert predict_priority(text) == expected
