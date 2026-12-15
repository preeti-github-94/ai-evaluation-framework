"""Public interfaces for running an evaluation."""

from .contracts import Case, Result, Scorer
from .runner import evaluate, predict

__all__ = ["Case", "Result", "Scorer", "evaluate", "predict"]
