"""Resolve a replay configuration without importing the metric registry."""

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from pathlib import Path

from .contracts import unit_score
from .files import parse_json


@dataclass(frozen=True)
class RunConfig:
    cases: Path
    predictions: Path
    metric: str
    baseline: Path | None = None
    minimum: float | None = None


def resolve_config(
    path: Path | None, overrides: Mapping[str, object], metrics: Collection[str]
) -> RunConfig:
    """Explicit arguments win. File paths are relative to the configuration file."""
    settings: dict[str, object] = {}
    if path is not None:
        data = parse_json(path.read_bytes())
        if not isinstance(data, dict):
            raise ValueError("Configuration must be a JSON object")
        settings.update(data)
    settings.update(overrides)
    unknown = settings.keys() - {"cases", "predictions", "baseline", "metric", "minimum"}
    if unknown:
        raise ValueError(f"Unknown configuration keys: {', '.join(sorted(unknown))}")

    def input_path(key: str) -> Path:
        value = settings.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} must be a non-empty path")
        if path is not None and key not in overrides:
            return path.parent / value
        return Path(value)

    cases = input_path("cases")
    predictions = input_path("predictions")
    metric = settings.get("metric")
    if not isinstance(metric, str) or metric not in metrics:
        raise ValueError(f"Choose a metric from: {', '.join(sorted(metrics))}")
    baseline = input_path("baseline") if "baseline" in settings else None
    minimum = unit_score(settings["minimum"], "Minimum") if "minimum" in settings else None
    return RunConfig(cases, predictions, metric, baseline, minimum)
