"""Strict JSON loading and input provenance for replay."""

import hashlib
import json
from pathlib import Path
from typing import NoReturn

from .contracts import Case
from .errors import Problem, ValidationError


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValidationError(Problem.DUPLICATE_KEY)
    return obj


def _invalid(token: str) -> NoReturn:
    raise ValidationError(Problem.INVALID_JSON)


def parse_json(raw: bytes) -> object:
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique,
            parse_constant=_invalid,
            parse_float=_finite,
        )
    except ValidationError:
        raise
    except (ValueError, RecursionError) as exc:
        raise ValidationError(Problem.INVALID_JSON) from exc


def _finite(token: str) -> float:
    value = float(token)
    if abs(value) == float("inf"):
        raise ValidationError(Problem.INVALID_JSON)
    return value


def load_cases(path: Path) -> tuple[list[Case], str]:
    raw = path.read_bytes()
    rows = parse_json(raw)
    if not isinstance(rows, list):
        raise ValidationError(Problem.CASES_FORMAT)
    cases = []
    for row in rows:
        if not isinstance(row, dict) or not {"id", "input"} <= row.keys() <= {
            "id",
            "input",
            "reference",
        }:
            raise ValidationError(Problem.CASES_FORMAT)
        cases.append(Case(**row))
    return cases, hashlib.sha256(raw).hexdigest()


def load_outputs(path: Path, fingerprint: str) -> dict[str, object]:
    run = parse_json(path.read_bytes())
    if not isinstance(run, dict) or run.get("dataset_sha256") != fingerprint:
        raise ValidationError(Problem.FINGERPRINT)
    outputs = run.get("outputs")
    if not isinstance(outputs, dict):
        raise ValidationError(Problem.OUTPUTS)
    return outputs
