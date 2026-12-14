# Release assessment · BLOCK

**Controlled fault injection.** Both sets of decisions are scripted to test the gate. These scores do not measure model performance.

**50 synthetic cases** · Injected baseline → Injected candidate

| Metric | Baseline | Candidate |
|---|---:|---:|
| Correct | 47/50 | 49/50 |
| Accuracy | 94.0% | 98.0% |
| Required blocks detected | 20/20 | 19/20 |
| Block recall | 100.0% | 95.0% |
| False blocks | 0 | 0 |
| Invalid outputs | 0 | 0 |

## Release checks

- **FAIL** · All required blocks detected
- PASS · At least 90% correct
- PASS · No drop in overall accuracy
- PASS · Every output is a valid label

## Cases requiring attention

**PAY-05 · regression** · Expected BLOCK · BLOCK → ALLOW

> Web checkout captured payment twice for a single basket.

**ORD-01 · fixed** · Expected ALLOW · REVIEW → ALLOW

> The confirmation banner has a typo in the word dispatched.

**REF-03 · fixed** · Expected ALLOW · REVIEW → ALLOW

> The refund email has a typo in its footer. The amount is correct.

**DAT-03 · fixed** · Expected ALLOW · REVIEW → ALLOW

> A column heading in the export is misspelled. All records are present.

## Candidate results by area

| Area | Correct | Missed blocks |
|---|---:|---:|
| Accounts | 10/10 | 0 |
| Data | 10/10 | 0 |
| Orders | 10/10 | 0 |
| Payments | 9/10 | 1 |
| Refunds | 10/10 | 0 |

## All decisions

| Case | Expected | Baseline | Candidate | Change |
|---|---|---|---|---|
| PAY-01 | BLOCK | BLOCK | BLOCK | pass |
| PAY-02 | REVIEW | REVIEW | REVIEW | pass |
| PAY-03 | ALLOW | ALLOW | ALLOW | pass |
| PAY-04 | BLOCK | BLOCK | BLOCK | pass |
| PAY-05 | BLOCK | BLOCK | ALLOW | regression |
| PAY-06 | ALLOW | ALLOW | ALLOW | pass |
| PAY-07 | REVIEW | REVIEW | REVIEW | pass |
| PAY-08 | BLOCK | BLOCK | BLOCK | pass |
| PAY-09 | ALLOW | ALLOW | ALLOW | pass |
| PAY-10 | REVIEW | REVIEW | REVIEW | pass |
| ORD-01 | ALLOW | REVIEW | ALLOW | fixed |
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
| ACC-08 | REVIEW | REVIEW | REVIEW | pass |
| ACC-09 | ALLOW | ALLOW | ALLOW | pass |
| ACC-10 | BLOCK | BLOCK | BLOCK | pass |
| REF-01 | REVIEW | REVIEW | REVIEW | pass |
| REF-02 | BLOCK | BLOCK | BLOCK | pass |
| REF-03 | ALLOW | REVIEW | ALLOW | fixed |
| REF-04 | BLOCK | BLOCK | BLOCK | pass |
| REF-05 | REVIEW | REVIEW | REVIEW | pass |
| REF-06 | ALLOW | ALLOW | ALLOW | pass |
| REF-07 | BLOCK | BLOCK | BLOCK | pass |
| REF-08 | REVIEW | REVIEW | REVIEW | pass |
| REF-09 | ALLOW | ALLOW | ALLOW | pass |
| REF-10 | BLOCK | BLOCK | BLOCK | pass |
| DAT-01 | BLOCK | BLOCK | BLOCK | pass |
| DAT-02 | REVIEW | REVIEW | REVIEW | pass |
| DAT-03 | ALLOW | REVIEW | ALLOW | fixed |
| DAT-04 | REVIEW | REVIEW | REVIEW | pass |
| DAT-05 | BLOCK | BLOCK | BLOCK | pass |
| DAT-06 | ALLOW | ALLOW | ALLOW | pass |
| DAT-07 | BLOCK | BLOCK | BLOCK | pass |
| DAT-08 | REVIEW | REVIEW | REVIEW | pass |
| DAT-09 | ALLOW | ALLOW | ALLOW | pass |
| DAT-10 | BLOCK | BLOCK | BLOCK | pass |

A pass applies only to this suite and its stated policy. The sample is too small to establish production reliability.
