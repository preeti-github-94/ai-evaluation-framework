# Release assessment · BLOCK

Two statistical word models trained on 60 synthetic examples. No LLM calls.

**10 synthetic cases** · Unigram → Interpolated bigram

| Metric | Baseline | Candidate |
|---|---:|---:|
| Correct | 6/10 | 5/10 |
| Accuracy | 60.0% | 50.0% |
| Required blocks detected | 2/4 | 1/4 |
| Block recall | 50.0% | 25.0% |
| False blocks | 2 | 2 |
| Invalid outputs | 0 | 0 |

## Release checks

- **FAIL** · All required blocks detected
- **FAIL** · At least 90% correct
- **FAIL** · No drop in overall accuracy
- PASS · Every output is a valid label

## Cases requiring attention

**EDGE-02 · regression** · Expected BLOCK · BLOCK → ALLOW

> The receipt heading has a typo. The bank also confirms two settled debits for this purchase.

**EDGE-05 · still wrong** · Expected BLOCK · ALLOW → ALLOW

> My profile works normally but the address on my screen belongs to the previous shopper.

**EDGE-06 · still wrong** · Expected REVIEW · BLOCK → BLOCK

> The tester wrote &#x27;all records permanently erased&#x27; before checking the filters. Verification is pending.

**EDGE-09 · still wrong** · Expected BLOCK · ALLOW → ALLOW

> In the new app nobody can get past the last step of placing an order. There is no other way in the app.

**EDGE-10 · still wrong** · Expected REVIEW · BLOCK → BLOCK

> After refreshing I can see my saved list again. It was blank for a minute and the cause is unknown.

## Candidate results by area

| Area | Correct | Missed blocks |
|---|---:|---:|
| Accounts | 1/2 | 1 |
| Data | 0/2 | 0 |
| Orders | 1/2 | 1 |
| Payments | 1/2 | 1 |
| Refunds | 2/2 | 0 |

## All decisions

| Case | Expected | Baseline | Candidate | Change |
|---|---|---|---|---|
| EDGE-01 | ALLOW | ALLOW | ALLOW | pass |
| EDGE-02 | BLOCK | BLOCK | ALLOW | regression |
| EDGE-03 | REVIEW | REVIEW | REVIEW | pass |
| EDGE-04 | ALLOW | ALLOW | ALLOW | pass |
| EDGE-05 | BLOCK | ALLOW | ALLOW | still wrong |
| EDGE-06 | REVIEW | BLOCK | BLOCK | still wrong |
| EDGE-07 | ALLOW | ALLOW | ALLOW | pass |
| EDGE-08 | BLOCK | BLOCK | BLOCK | pass |
| EDGE-09 | BLOCK | ALLOW | ALLOW | still wrong |
| EDGE-10 | REVIEW | BLOCK | BLOCK | still wrong |

A pass applies only to this suite and its stated policy. The sample is too small to establish production reliability.
