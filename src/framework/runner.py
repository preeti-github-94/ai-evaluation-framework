"""Execute a predictor or score saved outputs, independent of task semantics."""

from collections.abc import Callable, Mapping, Sequence
from math import fsum, isfinite

from .contracts import Case, Decision, Result, Scorer


def _ids(cases: Sequence[Case]) -> set[str]:
    if not cases:
        raise ValueError("Provide at least one case")
    ids: set[str] = set()
    for case in cases:
        if not isinstance(case.id, str) or not case.id.strip() or case.id in ids:
            raise ValueError("Case IDs must be unique non-empty strings")
        ids.add(case.id)
    return ids


def predict(cases: Sequence[Case], predictor: Callable[[object], object]) -> dict[str, object]:
    """Validate IDs before making any model calls."""
    _ids(cases)
    return {case.id: predictor(case.input) for case in cases}


def _unit(value: float, name: str) -> float:
    if type(value) not in (int, float) or not 0 <= value <= 1 or not isfinite(value):
        raise ValueError(f"{name} must be a finite number between 0 and 1")
    return float(value)


def evaluate(
    cases: Sequence[Case],
    outputs: Mapping[str, object],
    *,
    scorer: Scorer,
    metric: str,
    baseline: Mapping[str, object] | None = None,
    minimum: float | None = None,
) -> Result:
    """Scores are equally weighted. A baseline is informational, never an implicit gate."""
    ids = _ids(cases)
    if not metric.strip():
        raise ValueError("Provide a metric name")
    if minimum is not None:
        minimum = _unit(minimum, "Minimum")
    for role, predictions in (("candidate", outputs), ("baseline", baseline)):
        if predictions is not None and set(predictions) != ids:
            raise ValueError(f"{role} IDs must exactly match the cases")

    def score(case: Case, predictions: Mapping[str, object]) -> float:
        return _unit(scorer(case, predictions[case.id]), f"Score for {case.id}")

    rows = tuple(
        Decision(c.id, score(c, outputs), score(c, baseline) if baseline is not None else None)
        for c in cases
    )
    mean = fsum(row.score for row in rows) / len(rows)
    previous = None
    if baseline is not None:
        previous = fsum(row.baseline_score for row in rows if row.baseline_score is not None) / len(
            rows
        )
    return Result(
        metric, rows, mean, previous, minimum, None if minimum is None else mean >= minimum
    )
