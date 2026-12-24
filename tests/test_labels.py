import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from labels import label_answer, main_reason


@pytest.mark.parametrize(
    "is_correct, confidence, pace, expected",
    [
        (False, 100, 0.3, "Rushed"),  # rushed is checked before confidence
        (False, 100, 0.5, "Possible misconception"),  # exactly half pace is not fast
        (False, 75, 1.0, "Possible misconception"),
        (False, 50, 1.0, "Knowledge gap"),
        (True, 50, 0.3, "Shaky"),  # a fast right answer is not rushed
        (True, 75, 1.0, "Secure"),
        (False, 100, None, "Possible misconception"),  # no timing, as in Eedi
        (False, None, None, None),  # no confidence, no label
    ],
)
def test_label_answer(is_correct, confidence, pace, expected):
    assert label_answer(is_correct, confidence, pace) == expected


@pytest.mark.parametrize(
    "labels, expected",
    [
        (["Rushed", "Rushed", "Knowledge gap"], "Rushed"),
        (["Rushed", "Rushed", "Knowledge gap", "Knowledge gap"], "Mixed"),
        (["Rushed", "Rushed", None], "Not enough to say"),
    ],
)
def test_main_reason(labels, expected):
    assert main_reason(pd.Series(labels)) == expected
