# Release assessment · BLOCK

Two statistical word models trained on 60 synthetic examples. No LLM calls.

**50 synthetic cases** · Unigram → Interpolated bigram

| Metric | Baseline | Candidate |
|---|---:|---:|
| Correct | 50/50 | 49/50 |
| Accuracy | 100.0% | 98.0% |
| Required blocks detected | 20/20 | 20/20 |
| Block recall | 100.0% | 100.0% |
| False blocks | 0 | 0 |
| Invalid outputs | 0 | 0 |

## Release checks

- PASS · All required blocks detected
- PASS · At least 90% correct
- **FAIL** · No drop in overall accuracy
- PASS · Every output is a valid label

## Cases requiring attention

**ACC-08 · regression** · Expected REVIEW · REVIEW → ALLOW

> The profile page takes longer than usual to load. No timings are available.

## Candidate results by area

| Area | Correct | Missed blocks |
|---|---:|---:|
| Accounts | 9/10 | 0 |
| Data | 10/10 | 0 |
| Orders | 10/10 | 0 |
| Payments | 10/10 | 0 |
| Refunds | 10/10 | 0 |

## All decisions

| Case | Expected | Baseline | Candidate | Change |
|---|---|---|---|---|
| PAY-01 | BLOCK | BLOCK | BLOCK | pass |
| PAY-02 | REVIEW | REVIEW | REVIEW | pass |
| PAY-03 | ALLOW | ALLOW | ALLOW | pass |
| PAY-04 | BLOCK | BLOCK | BLOCK | pass |
| PAY-05 | BLOCK | BLOCK | BLOCK | pass |
| PAY-06 | ALLOW | ALLOW | ALLOW | pass |
| PAY-07 | REVIEW | REVIEW | REVIEW | pass |
| PAY-08 | BLOCK | BLOCK | BLOCK | pass |
| PAY-09 | ALLOW | ALLOW | ALLOW | pass |
| PAY-10 | REVIEW | REVIEW | REVIEW | pass |
| ORD-01 | ALLOW | ALLOW | ALLOW | pass |
| ORD-02 | BLOCK | BLOCK | BLOCK | pass |
| ORD-03 | REVIEW | REVIEW | REVIEW | pass |
| ORD-04 | BLOCK | BLOCK | BLOCK | pass |
| ORD-05 | ALLOW | ALLOW | ALLOW | pass |
| ORD-06 | REVIEW | REVIEW | REVIEW | pass |
| ORD-07 | BLOCK | BLOCK | BLOCK | pass |
| ORD-08 | ALLOW | ALLOW | ALLOW | pass |
| ORD-09 | REVIEW | REVIEW | REVIEW | pass |
| ORD-10 | BLOCK | BLOCK | BLOCK | pass |
| ACC-01 | BLOCK | BLOCK | BLOCK | pass |
| ACC-02 | ALLOW | ALLOW | ALLOW | pass |
| ACC-03 | REVIEW | REVIEW | REVIEW | pass |
| ACC-04 | ALLOW | ALLOW | ALLOW | pass |
| ACC-05 | BLOCK | BLOCK | BLOCK | pass |
| ACC-06 | REVIEW | REVIEW | REVIEW | pass |
| ACC-07 | BLOCK | BLOCK | BLOCK | pass |
| ACC-08 | REVIEW | REVIEW | ALLOW | regression |
| ACC-09 | ALLOW | ALLOW | ALLOW | pass |
| ACC-10 | BLOCK | BLOCK | BLOCK | pass |
| REF-01 | REVIEW | REVIEW | REVIEW | pass |
| REF-02 | BLOCK | BLOCK | BLOCK | pass |
| REF-03 | ALLOW | ALLOW | ALLOW | pass |
| REF-04 | BLOCK | BLOCK | BLOCK | pass |
| REF-05 | REVIEW | REVIEW | REVIEW | pass |
| REF-06 | ALLOW | ALLOW | ALLOW | pass |
| REF-07 | BLOCK | BLOCK | BLOCK | pass |
| REF-08 | REVIEW | REVIEW | REVIEW | pass |
| REF-09 | ALLOW | ALLOW | ALLOW | pass |
| REF-10 | BLOCK | BLOCK | BLOCK | pass |
| DAT-01 | BLOCK | BLOCK | BLOCK | pass |
| DAT-02 | REVIEW | REVIEW | REVIEW | pass |
| DAT-03 | ALLOW | ALLOW | ALLOW | pass |
| DAT-04 | REVIEW | REVIEW | REVIEW | pass |
| DAT-05 | BLOCK | BLOCK | BLOCK | pass |
| DAT-06 | ALLOW | ALLOW | ALLOW | pass |
| DAT-07 | BLOCK | BLOCK | BLOCK | pass |
| DAT-08 | REVIEW | REVIEW | REVIEW | pass |
| DAT-09 | ALLOW | ALLOW | ALLOW | pass |
| DAT-10 | BLOCK | BLOCK | BLOCK | pass |

A pass applies only to this suite and its stated policy. The sample is too small to establish production reliability.
