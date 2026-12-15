"""Scoring rules available to the command line."""

from framework import Scorer

from .exact import exact_match

METRICS: dict[str, Scorer] = {"exact": exact_match}
