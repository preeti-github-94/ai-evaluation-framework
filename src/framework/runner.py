"""Execute a predictor or score saved outputs, independent of task semantics."""

from collections.abc import Callable, Mapping, Sequence
from math import fsum

from .contracts import Case, Decision, Result, Scorer, unit_score
from .errors import Problem, ValidationError


def _ids(cases: Sequence[Case]) -> set[str]:
    if not cases:
        raise ValidationError(Problem.EMPTY_SUITE)
    ids: set[str] = set()
    for case in cases:
        if not isinstance(case.id, str) or not case.id.strip() or case.id in ids:
            raise ValidationError(Problem.CASE_IDS)
        ids.add(case.id)
    return ids


def predict(cases: Sequence[Case], predictor: Callable[[object], object]) -> dict[str, object]:
    """Validate IDs before making any model calls."""
    _ids(cases)
    return {case.id: predictor(case.input) for case in cases}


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
        raise ValidationError(Problem.METRIC)
    if minimum is not None:
        minimum = unit_score(minimum, Problem.MINIMUM)
    for problem, predictions in (
        (Problem.CANDIDATE_IDS, outputs),
        (Problem.BASELINE_IDS, baseline),
    ):
        if predictions is not None and set(predictions) != ids:
            raise ValidationError(problem)

    def score(case: Case, predictions: Mapping[str, object]) -> float:
        return unit_score(scorer(case, predictions[case.id]), Problem.SCORE)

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
