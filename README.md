# AI evaluation framework

Run a model or replay saved predictions, score them with a chosen rule and compare the result with an optional baseline. No dataset, domain policy, model weights or release threshold ships with the project.

## Getting started

Use Python 3.10+ and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run these commands at the repository root.

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked release-eval --help
```

The evaluator uses the standard library at runtime. Development dependencies are locked separately. Tests use temporary values and require no credentials or model downloads.

## Two layers

| Location | Responsibility |
| --- | --- |
| [Framework](src/framework/) | Define cases, call predictors, validate saved runs, align IDs, aggregate scores and apply an optional minimum. |
| [Evaluations](src/evals/) | Decide what a good answer means. Register scoring functions for the CLI here. |
| [CLI](src/release_eval.py) | Select a metric, read saved runs and print the result as JSON. |

The evaluation layer imports the framework. The framework has no dependency on a particular metric. Add a new scoring rule without editing the runner.

## Python API

Once you have cases and a model, pass a callable that accepts one input. The predictor receives only the input. The scorer receives the full case and the prediction.

```python
from framework import evaluate, predict
from evals import METRICS

def run_comparison(cases, model, baseline=None):
    outputs = predict(cases, model)
    return evaluate(cases, outputs, metric="exact", scorer=METRICS["exact"], baseline=baseline)
```

A case has a unique non-blank string id, an input and an optional reference. Inputs may be structured. The built-in exact metric compares JSON values, including types, case, whitespace and array ordering. Object key order is ignored. An explicit null is a valid reference. An absent reference requires a scorer that can work without one.

A scorer returns a finite number from 0 to 1, with higher scores indicating better performance. To use a custom metric in Python, pass its name and callable to evaluate. For CLI use, register it in [evals/__init__.py](src/evals/__init__.py). The first version weights all cases equally. No candidate automatically passes or fails based on its baseline.

## Replay saved outputs

Keep private inputs outside Git. The root local-data/ and runs/ directories are ignored. When you choose a domain, supply these files.

- **Cases** are a JSON array of objects with id, input and optional reference.
- **Predictions** are a JSON object with dataset_sha256 and outputs. The fingerprint is the SHA-256 of the exact case file bytes. Outputs map every case ID to a prediction.
- **Baseline** uses the same prediction format and fingerprint.

To produce the prediction file from your own model, use this helper with a new output path.

```python
import json
from framework import predict
from framework.files import load_cases

def save_predictions(case_path, output_path, model):
    cases, digest = load_cases(case_path)
    record = {"dataset_sha256": digest, "outputs": predict(cases, model)}
    with output_path.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, allow_nan=False)
```

Both paths above are pathlib.Path objects. With your own files in place, run the following command.

```bash
uv run --locked release-eval --cases local-data/cases.json \
  --predictions local-data/candidate.json --metric exact
```

Add `--baseline local-data/baseline.json` to compare scores. Use `--minimum` with a number between 0 and 1 only when a threshold is justified. The report contains case IDs, scores, the dataset fingerprint and the mean. Treat IDs as potentially sensitive.

| Exit | Meaning |
| --- | --- |
| 0 | Scored successfully. If a minimum was supplied, the mean met it. |
| 1 | Candidate mean fell below the requested minimum. |
| 2 | Invalid arguments, input files or scoring configuration. |

Without a minimum, passed is null. A successful execution alone makes no release recommendation.

## Reuse a run configuration

For repeated runs, save the following JSON as `local-data/run.json` alongside your case file and saved predictions. The filenames are examples. Supply your own data.

```json
{
  "cases": "cases.json",
  "predictions": "candidate.json",
  "metric": "exact"
}
```

```bash
uv run --locked release-eval --config local-data/run.json
uv run --locked release-eval --config local-data/run.json --minimum 0.8
```

The first command reports scores without a release decision. The second applies an illustrative minimum for that run only. Add `baseline` for a saved comparison file or `minimum` for a numeric threshold between 0 and 1 inclusive. Omit unused optional keys.

- The CLI reads a file only when you pass `--config`. Existing flag-only commands still work.
- A file may contain a subset of settings. Explicit flags override matching keys. The combined settings must specify cases, predictions and a registered metric.
- Paths in the JSON file are relative to its own directory. Paths passed as flags are relative to the current working directory.
- Duplicate keys, unknown keys and invalid effective settings cause exit 2 before scoring. Keep credentials out of the file.

## Scope and migration

The previous domain-specific offline models, canary, chat commands, CSV format and reports have been retired in this branch. Existing saved runs need conversion to the new input contract. No model provider or domain has been selected. See [CONTRIBUTING.md](CONTRIBUTING.md) for checks and packaging.
