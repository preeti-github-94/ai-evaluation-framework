"""Exact JSON equality, preserving types and array order."""

import json

from framework import Case
from framework.errors import Problem, ValidationError


def exact_match(case: Case, output: object) -> float:
    if not case.has_reference:
        raise ValidationError(Problem.REFERENCE)

    def canonical(value: object) -> str:
        return json.dumps(value, sort_keys=True, allow_nan=False)

    return float(canonical(case.reference) == canonical(output))
