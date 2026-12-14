"""Score decisions against a fixed policy. Invalid answers always fail closed."""

import csv
import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
LABELS = ("ALLOW", "BLOCK", "REVIEW")


@dataclass(frozen=True)
class Case:
    id: str
    area: str
    expected: str
    report: str


def read_csv(path, keys):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != keys:
            raise ValueError(f"{path.name} must have columns {keys}")
        rows = list(reader)
    if not rows or any(None in row or not all(v and v.strip() for v in row.values())
                       for row in rows):
        raise ValueError(f"Empty or malformed data in {path.name}")
    return rows


def norm(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def load_cases(path=DATA / "scenarios.csv"):
    cases = [Case(**row) for row in read_csv(path, ["id", "area", "expected", "report"])]
    if len({c.id for c in cases}) != len(cases) or len({norm(c.report) for c in cases}) != len(cases):
        raise ValueError("Duplicate ID or normalised report")
    if {c.expected for c in cases} != set(LABELS):
        raise ValueError("The suite must cover all three labels and only those labels")
    if any(not re.fullmatch(r"[A-Z]+-\d+", c.id) for c in cases):
        raise ValueError("Use IDs such as PAY-01")
    return cases


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def data_id(cases):
    source = json.dumps([vars(c) for c in cases], sort_keys=True).encode()
    return {"cases": hashlib.sha256(source).hexdigest(), "policy": digest(DATA / "policy.txt")}


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def load_run(path, cases):
    run = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    validate(run, cases)
    return run


def validate(run, cases):
    if not isinstance(run, dict) or run.get("dataset") != data_id(cases):
        raise ValueError("Input suite or policy fingerprint mismatch")
    if not isinstance(run.get("name"), str) or not run["name"].strip():
        raise ValueError("A run needs a non-empty model name")
    outputs = run.get("outputs")
    if not isinstance(outputs, dict) or set(outputs) != {c.id for c in cases}:
        raise ValueError("Run IDs must exactly match the suite")
    if not all(isinstance(v, str) for v in outputs.values()):
        raise ValueError("Each response must be a string")


def label(text):
    value = text.strip()
    return value if value in LABELS else "INVALID"


def metrics(cases, predictions):
    matrix = {y: dict.fromkeys((*LABELS, "INVALID"), 0) for y in LABELS}
    for case in cases:
        matrix[case.expected][predictions[case.id]] += 1
    correct = sum(matrix[y][y] for y in LABELS)
    support = sum(matrix["BLOCK"].values())
    return {
        "correct": correct,
        "total": len(cases),
        "accuracy": correct / len(cases),
        "critical_found": matrix["BLOCK"]["BLOCK"],
        "critical_total": support,
        "critical_recall": matrix["BLOCK"]["BLOCK"] / support,
        "false_blocks": sum(matrix[y]["BLOCK"] for y in ("REVIEW", "ALLOW")),
        "invalid": sum(matrix[y]["INVALID"] for y in LABELS),
        "confusion": matrix,
    }


def compare(cases, baseline, candidate):
    runs = (baseline, candidate)
    for run in runs:
        validate(run, cases)
    left, right = ({k: label(v) for k, v in run["outputs"].items()} for run in runs)
    a, b = metrics(cases, left), metrics(cases, right)
    rows = []
    for c in cases:
        was, now = left[c.id] == c.expected, right[c.id] == c.expected
        change = {(True, False): "regression", (False, True): "fixed",
                  (True, True): "pass", (False, False): "still wrong"}[was, now]
        rows.append({**vars(c), "baseline": left[c.id], "candidate": right[c.id],
                     "change": change})
    checks = {
        "All required blocks detected": b["critical_found"] == b["critical_total"],
        "At least 90% correct": 10 * b["correct"] >= 9 * b["total"],
        "No drop in overall accuracy": b["correct"] >= a["correct"],
        "Every output is a valid label": b["invalid"] == 0,
    }
    return {
        "verdict": "PASS" if all(checks.values()) else "BLOCK",
        "checks": checks,
        "baseline": {"name": baseline["name"], **a},
        "candidate": {"name": candidate["name"], **b},
        "changes": dict(Counter(row["change"] for row in rows)),
        "cases": rows,
    }
