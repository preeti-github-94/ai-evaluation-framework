"""Stable validation codes with messages safe to display to CLI callers."""

from enum import Enum


class Problem(Enum):
    ARGUMENTS = "Invalid command arguments. Check option names and values with --help."
    CONFIG_OBJECT = "Configuration must be a JSON object."
    UNKNOWN_SETTING = "Unknown configuration key. Check spelling against --help."
    CASES_PATH = "Provide a non-empty cases path."
    PREDICTIONS_PATH = "Provide a non-empty predictions path."
    BASELINE_PATH = "Provide a non-empty baseline path."
    METRIC = "Choose a registered metric listed by --help."
    MINIMUM = "Minimum must be a finite number between 0 and 1."
    DUPLICATE_KEY = "Duplicate JSON key. Keep each key only once."
    INVALID_JSON = "Check UTF-8 JSON syntax, nesting, property names and numeric values."
    CASES_FORMAT = "Expected a JSON array of cases with id, input and optional reference."
    EMPTY_SUITE = "Provide at least one case."
    CASE_IDS = "Use unique non-empty string case IDs."
    FINGERPRINT = "Predictions must match the dataset SHA-256. Check the selected case file."
    OUTPUTS = "Provide an outputs object keyed by case ID."
    CANDIDATE_IDS = "Candidate IDs must exactly match the cases."
    BASELINE_IDS = "Baseline IDs must exactly match the cases."
    REFERENCE = "Exact match requires a reference for every case."
    SCORE = "Score must be a finite number between 0 and 1."


class ValidationError(ValueError):
    def __init__(self, problem: Problem):
        self.problem = problem
        super().__init__(problem.value)
