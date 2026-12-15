"""Strict JSON loading and input provenance for replay."""

import hashlib
import json
from pathlib import Path
from typing import NoReturn

from .contracts import Case


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def _invalid(token: str) -> NoReturn:
    raise ValueError(f"Invalid JSON constant: {token}")


def parse_json(raw: bytes) -> object:
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_invalid, parse_float=_finite
    )


def _finite(token: str) -> float:
    value = float(token)
    if abs(value) == float("inf"):
        raise ValueError("Number out of range")
    return value


def load_cases(path: Path) -> tuple[list[Case], str]:
    raw = path.read_bytes()
    rows = parse_json(raw)
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of cases")
    cases = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not {"id", "input"} <= row.keys() <= {
            "id",
            "input",
            "reference",
        }:
            raise ValueError(f"Case {i} needs id, input and optional reference")
        cases.append(Case(**row))
    return cases, hashlib.sha256(raw).hexdigest()


def load_outputs(path: Path, fingerprint: str) -> dict[str, object]:
    run = parse_json(path.read_bytes())
    if not isinstance(run, dict) or run.get("dataset_sha256") != fingerprint:
        raise ValueError("Predictions must match the dataset SHA-256")
    outputs = run.get("outputs")
    if not isinstance(outputs, dict):
        raise ValueError("Expected outputs keyed by case ID")
    return outputs
