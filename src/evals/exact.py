"""Exact JSON equality, preserving types and array order."""

import json

from framework import Case


def exact_match(case: Case, output: object) -> float:
    if not case.has_reference:
        raise ValueError(f"Exact match requires a reference for {case.id}")

    def canonical(value: object) -> str:
        return json.dumps(value, sort_keys=True, allow_nan=False)

    return float(canonical(case.reference) == canonical(output))
