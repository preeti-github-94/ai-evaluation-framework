# AI Evaluation & Release Readiness

**Would you release a model that got 49 of 50 cases right?**

I tested a bug triage classifier on a synthetic retail application. It caught every release blocker in the main suite. When I put two problems in the same report, it missed a double charge.

> The receipt heading has a typo. The bank also confirms two settled debits for this purchase.

The policy requires **BLOCK**. The candidate answered **ALLOW**. [Inspect the failure in EDGE-02](examples/challenge.md#cases-requiring-attention).

This Python framework compares two sets of decisions, explains regressions case by case and returns a release verdict that CI can enforce. You can reproduce the results offline, replay your own predictions or connect two local chat endpoints.

## Reproduce the experiment

From the repository root, use Python 3.10 or newer. The built-in runs need only the standard library.

```bash
python3 -m release_eval offline
python3 -m release_eval offline --suite challenge
python3 -m release_eval canary --gate
```

The last command should return **exit code 1**. It deliberately injects an unsafe change. Each run writes a Markdown report, JSON metrics, the full decision trace and both sets of predictions under `runs/<suite>/<mode>/`.

| Experiment | Baseline | Candidate | Candidate caught | Result |
|---|---:|---:|---:|---|
| [50 standard cases](examples/standard.md) | 50/50 | 49/50 | 20/20 blockers | **BLOCK** · one new error |
| [10 challenge cases](examples/challenge.md) | 6/10 | 5/10 | 1/4 blockers | **BLOCK** · three missed blockers |
| [Controlled fault injection](examples/canary.md) | 47/50 | 49/50 | 19/20 blockers | **BLOCK** · missed a double charge |

The first two rows are measured results from a unigram model and an interpolated bigram model. The final row uses scripted predictions to test the gate. None of these rows represents a production system or a large language model.

<p align="center"><img src="examples/release-check.png" width="560" alt="The candidate got 49 out of 50 standard cases and 5 out of 10 challenge cases correct. It missed three of four blockers in the challenge set."></p>

## What the experiment measures

The [decision policy](data/policy.txt) uses three labels. **BLOCK** covers confirmed money movement errors, disclosure of another customer's private data, irreversible loss or a completely unavailable flow without a workaround. **ALLOW** covers purely cosmetic issues. **REVIEW** means the evidence is incomplete, the effect is partial or the case falls outside those rules.

- [Training data](data/training.csv) contains 60 synthetic reports with 20 examples per label. Both small statistical models use the same training set and equal class priors. They estimate word probabilities separately for each label with add-one smoothing. The candidate gives 70% weight to the previous-word context after the first token.
- [Standard suite](data/scenarios.csv) covers payments, orders, accounts, refunds and data. It deliberately pairs Android and web double charges. The evaluator holds the reference labels and passes only report text to each predictor.
- [Challenge suite](data/challenge.csv) was written **after** seeing the high standard scores. It probes negation, mixed severity, quoted claims and unfamiliar wording. The models were unchanged. Treat it as a diagnostic set, not an independent estimate of performance.
- [Scorer](release_eval/core.py) records both confusion matrices, block recall, false blocks, invalid outputs, fixes and regressions. Normalised duplicate checks catch exact overlap. Similar language can still make synthetic examples easy.

The two classifiers share a weakness. Both missed an address disclosure in EDGE-05. A comparison that only highlighted new regressions would hide that failure.

## Release policy

The candidate must meet all four conditions independently on each selected suite.

| Check | Threshold | Reason |
|---|---|---|
| Required blocks | 100% recall | Even a review response misses the required stop |
| Overall accuracy | At least 90% | Set a minimum for routine cases |
| Relative accuracy | At least the baseline score | Prevent a net decline |
| Output contract | Zero invalid labels | Avoid silently accepting ambiguous answers |

These thresholds illustrate a conservative policy for this exercise. One case moves the main score by two percentage points. A real rollout needs business owners to review the labels and thresholds, new held-out incidents, repeated runs for variable systems and estimates of uncertainty. Thresholds alone cannot certify production readiness.

## Run your own comparison

### Local chat models

Start two local servers that accept OpenAI-compatible chat completions. Replace the example model names and ports with the identifiers served by those endpoints.

```bash
python3 -m release_eval chat --baseline model-a --candidate model-b --ports 8080 8081 --out runs/local
```

The adapter sends the policy and one synthetic report per request to `127.0.0.1`. It sets temperature to zero and a 16-token output limit. It expects exactly one uppercase label after trimming whitespace. An unexpected label counts as invalid. A malformed response envelope or an HTTP failure aborts evaluation. The adapter has a mocked protocol test. The published results above use offline models.

### Replay and enforce

Run the offline command first. Use the resulting prediction files as templates. Keep the suite and policy fingerprints, replace the name and map every case ID to one output string. Use a separate output folder.

```bash
python3 -m release_eval replay \
  --baseline runs/scenarios/offline/baseline.json \
  --candidate runs/scenarios/offline/candidate.json \
  --out runs/review --gate
```

| Exit | Meaning |
|---|---|
| 0 | Report produced. With `--gate`, all release checks passed |
| 1 | `--gate` blocked the candidate |
| 2 | Bad input, incomplete run or endpoint error. Discard any old report in the output folder |

Replay rejects duplicate keys, missing or additional case IDs and mismatched dataset or policy fingerprints. Fingerprints identify the inputs and do not verify who generated the predictions. Keep private client data outside the repository.

### Verify the framework

```bash
python3 -m unittest discover -s tests -v
```

The [CI workflow](.github/workflows/evaluation.yml) checks the scoring rules, reproduces the three committed reports and requires the injected regression to exit with code 1. A green framework check means the evaluator behaved as expected. To gate a model release, run the actual candidate comparison with `--gate` and propagate its exit status.

## Next experiment

Compare two instruction-tuned models on the same policy, repeat each prompt and measure how often the release decision changes. Track latency and cost alongside quality.

**Preeti Tripathy** · [LinkedIn](https://www.linkedin.com/in/preeti-tripathy94/) · [Preeti Studio case study](https://github.com/preeti-github-94/preeti-studio-case-study)

See the [contribution guide](CONTRIBUTING.md) for local checks, issue and PR conventions, and the evidence required for a release decision.
