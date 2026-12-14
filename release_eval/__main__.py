"""Run a comparison or use the release verdict as a CI exit status."""

import argparse
import csv
import http.client
from pathlib import Path

from .core import DATA, compare, data_id, load_cases, load_run
from .models import canary, chat, offline
from .report import write_report

DESCRIPTIONS = {
    "offline": "Two statistical word models trained on 60 synthetic examples. No LLM calls.",
    "canary": "**Controlled fault injection.** Both sets of decisions are scripted to test "
              "the gate. These scores do not measure model performance.",
    "replay": "Saved predictions scored against a matching suite and policy.",
    "chat": "Local chat inference. One answer per case per endpoint. Model names are supplied by the operator.",
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=DESCRIPTIONS, nargs="?", default="offline")
    parser.add_argument("--suite", choices=["scenarios", "challenge"], default="scenarios")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--gate", action="store_true", help="Exit 1 on BLOCK")
    parser.add_argument("--baseline", help="Run JSON file for replay, or model name for chat")
    parser.add_argument("--candidate", help="Run JSON file for replay, or model name for chat")
    parser.add_argument("--ports", type=int, nargs=2, metavar=("BASE", "NEW"))
    args = parser.parse_args(argv)
    names = [args.baseline, args.candidate]
    if args.mode in ("chat", "replay") and not all(names):
        parser.error("provide --baseline and --candidate")
    if args.mode in ("offline", "canary") and any(names):
        parser.error("model names and paths apply only to chat and replay")
    if args.mode != "chat" and args.ports:
        parser.error("--ports applies only to chat")
    ports = args.ports or [8080, 8081]
    if not all(1 <= p <= 65535 for p in ports):
        parser.error("ports must be between 1 and 65535")
    out = args.out or Path("runs") / args.suite / args.mode
    try:
        cases = load_cases(DATA / f"{args.suite}.csv")
        required = {"scenarios": 50, "challenge": 10}[args.suite]
        if len(cases) != required:
            raise ValueError(f"Expected {required} cases for {args.suite}")
        if args.mode == "offline":
            runs = offline(cases)
        elif args.mode == "canary":
            runs = canary(cases)
        elif args.mode == "replay":
            targets = {(out / f"{key}.json").resolve() for key in ("baseline", "candidate", "report")}
            if any(Path(name).resolve() in targets for name in names):
                raise ValueError("Choose a separate --out folder to preserve replay inputs")
            runs = [load_run(Path(name), cases) for name in names]
        else:
            runs = [chat(cases, name, port) for name, port in zip(names, ports)]
        result = compare(cases, *runs)
        result.update(description=DESCRIPTIONS[args.mode], mode=args.mode,
                      suite=args.suite, dataset=data_id(cases))
        write_report(out, result, runs)
    except (ValueError, OSError, csv.Error, http.client.HTTPException) as exc:
        parser.error(str(exc))
    print(f'{args.mode} · {args.suite} · {result["verdict"]} · {out / "report.md"}')
    for key in ("baseline", "candidate"):
        r = result[key]
        print(f'{key} · {r["correct"]}/{r["total"]} correct · '
              f'{r["critical_found"]}/{r["critical_total"]} required blocks')
    for name, passed in result["checks"].items():
        if not passed:
            print(f"FAIL · {name}")
    return int(args.gate and result["verdict"] == "BLOCK")


if __name__ == "__main__":
    raise SystemExit(main())
