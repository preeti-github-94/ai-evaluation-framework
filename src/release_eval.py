"""Wire the selected evaluation rule to the framework."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import NoReturn

from evals import METRICS
from framework import evaluate
from framework.config import resolve_config
from framework.errors import Problem, ValidationError
from framework.events import RunEvents
from framework.files import load_cases, load_outputs


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse messages can contain arbitrary user-supplied arguments.
        raise ValidationError(Problem.ARGUMENTS)


def _run(argv: list[str] | None, events: RunEvents) -> int:
    parser = Parser(description=__doc__, argument_default=argparse.SUPPRESS, allow_abbrev=False)
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="JSON settings file. Explicit flags override file values.",
    )
    parser.add_argument("--cases", help="JSON array of cases")
    parser.add_argument("--predictions", help="Saved candidate run")
    parser.add_argument("--baseline", help="Optional saved run for comparison")
    parser.add_argument("--metric", choices=sorted(METRICS))
    parser.add_argument("--minimum", type=float, help="Optional lower bound for the mean score")
    parser.add_argument(
        "--log-level",
        choices=["error", "info"],
        default="error",
        help="Write JSON Lines to stderr (default: error)",
    )
    options = vars(parser.parse_args(argv))
    config_path = options.pop("config")
    events.verbose = options.pop("log_level") == "info"
    events.stage = "configuration"
    events.emit("run_started")
    args = resolve_config(config_path, options, METRICS.keys())
    events.stage = "cases"
    cases, digest = load_cases(args.cases)
    events.stage = "predictions"
    outputs = load_outputs(args.predictions, digest)
    baseline = None
    if args.baseline:
        events.stage = "baseline"
        baseline = load_outputs(args.baseline, digest)
    events.emit("inputs_loaded", case_count=len(cases), has_baseline=baseline is not None)
    events.stage = "scoring"
    result = evaluate(
        cases,
        outputs,
        metric=args.metric,
        scorer=METRICS[args.metric],
        baseline=baseline,
        minimum=args.minimum,
    )
    events.stage = "report"
    print(json.dumps({"dataset_sha256": digest, **asdict(result)}, indent=2), flush=True)
    code = int(result.passed is False)
    events.emit("run_completed", exit_code=code, passed=result.passed)
    return code


def main(argv: list[str] | None = None) -> int:
    events = RunEvents(sys.stderr)
    try:
        return _run(argv, events)
    except ValidationError as exc:
        status, code, message = 2, exc.problem.name, exc.problem.value
    except OSError:
        if events.stage in {"configuration", "cases", "predictions", "baseline"}:
            status, code, message = 2, "IO_ERROR", "Check the input file location and permissions."
        else:
            status, code, message = 3, "IO_ERROR", "Check I/O access for the indicated stage."
    except Exception:
        status, code, message = (
            3,
            "INTERNAL_ERROR",
            "Unexpected failure. Check the indicated stage.",
        )
    events.emit("run_failed", level="ERROR", code=code, message=message, exit_code=status)
    raise SystemExit(status)


if __name__ == "__main__":
    raise SystemExit(main())
