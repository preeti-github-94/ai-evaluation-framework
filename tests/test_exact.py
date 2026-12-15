import pytest

from evals.exact import exact_match
from framework import Case


@pytest.mark.parametrize(
    "reference,output,expected",
    [
        (None, None, 1),
        (True, 1, 0),
        ("a", "A", 0),
        ([1, 2], [2, 1], 0),
        ({"x": [1], "y": 2}, {"y": 2, "x": [1]}, 1),
    ],
)
def test_exact_json(reference, output, expected):
    assert exact_match(Case("a", None, reference), output) == expected


def test_missing_reference_differs_from_null():
    with pytest.raises(ValueError, match="reference"):
        exact_match(Case("a", None), None)
