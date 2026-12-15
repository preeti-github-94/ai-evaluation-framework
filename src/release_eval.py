"""Wire the selected evaluation rule to the framework."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from evals import METRICS
from framework import evaluate
from framework.files import load_cases, load_outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True, help="JSON array of cases")
    parser.add_argument("--predictions", type=Path, required=True, help="Saved candidate run")
    parser.add_argument("--baseline", type=Path, help="Optional saved run for comparison")
    parser.add_argument("--metric", choices=sorted(METRICS), required=True)
    parser.add_argument("--minimum", type=float, help="Optional lower bound for the mean score")
    args = parser.parse_args(argv)
    try:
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
