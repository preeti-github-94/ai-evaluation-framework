"""Wire the selected evaluation rule to the framework."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from evals import METRICS
from framework import evaluate
from framework.config import resolve_config
from framework.files import load_cases, load_outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, argument_default=argparse.SUPPRESS, allow_abbrev=False
    )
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
    options = vars(parser.parse_args(argv))
    config_path = options.pop("config")
    try:
        args = resolve_config(config_path, options, METRICS.keys())
        cases, digest = load_cases(args.cases)
        result = evaluate(
            cases,
            load_outputs(args.predictions, digest),
            metric=args.metric,
            scorer=METRICS[args.metric],
            baseline=load_outputs(args.baseline, digest) if args.baseline else None,
            minimum=args.minimum,
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"dataset_sha256": digest, **asdict(result)}, indent=2))
    return int(result.passed is False)


if __name__ == "__main__":
    raise SystemExit(main())
