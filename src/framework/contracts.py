"""Shared types. Predictors receive inputs only. Scorers receive the full case."""

from dataclasses import dataclass
from enum import Enum
from math import isfinite
from typing import Callable

from .errors import Problem, ValidationError


class Missing(Enum):
    REFERENCE = "missing"


@dataclass(frozen=True)
class Case:
    id: str
    input: object
    reference: object = Missing.REFERENCE

    @property
    def has_reference(self) -> bool:
        return self.reference is not Missing.REFERENCE


Scorer = Callable[[Case, object], float]


@dataclass(frozen=True)
class Decision:
    id: str
    score: float
    baseline_score: float | None = None


@dataclass(frozen=True)
class Result:
    metric: str
    cases: tuple[Decision, ...]
    mean_score: float
    baseline_mean: float | None
    minimum: float | None
    passed: bool | None


def unit_score(value: object, problem: Problem) -> float:
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not 0 <= value <= 1
        or not isfinite(value)
    ):
        raise ValidationError(problem)
    return float(value)
