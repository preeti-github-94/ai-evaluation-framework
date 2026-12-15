"""Validate both benchmark runs and replay their decisions without model weights."""

import argparse
import json
from pathlib import Path

from release_eval.core import DATA, compare, load_cases, load_run
from release_eval.report import markdown

SUITES = {"scenarios": 50, "challenge": 10}
MODELS = {"baseline": "Qwen2.5-0.5B-Instruct", "candidate": "Qwen2.5-1.5B-Instruct"}


def replay(root):
    results, inputs = {}, {}
    for suite, size in SUITES.items():
        cases = load_cases(DATA / f"{suite}.csv")
        if len(cases) != size:
            raise ValueError(f"Wrong case count for {suite}")
        runs = {}
        for role, model in MODELS.items():
            path = root / suite / f"{role}.json"
            run = load_run(path, cases)
            settings = {"model": model, "temperature": 0, "max_tokens": 16}
            if run["name"] != model or run.get("settings") != settings:
                raise ValueError(f"Unexpected model or settings in {path}")
            runs[role] = run
            inputs[f"{suite}/{role}.json"] = run
        result = compare(cases, runs["baseline"], runs["candidate"])
        result["description"] = (
            "EVAL-001 · Q4_K_M · llama.cpp b8500 · CPU · single run at temperature 0. "
            "See the [experiment notes](../README.md) for the model files and limitations."
        )
        results[suite] = result
    return results, inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--publish-summary", action="store_true",
                        help="Print the four synthetic prediction records for CI review")
    args = parser.parse_args()
    results, inputs = replay(args.root)
    for suite, result in results.items():
        (args.root / suite / "report.md").write_text(markdown(result), encoding="utf-8")
        print(f'{suite} · {result["verdict"]} · {result["changes"]}')
    if args.publish_summary:
        for path, run in inputs.items():
            print("EVAL-001-DATA " + json.dumps([path, run], separators=(",", ":")))


if __name__ == "__main__":
    main()
