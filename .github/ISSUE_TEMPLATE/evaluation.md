---
name: Evaluation experiment
about: Test a model, prompt or release policy against a reproducible baseline
title: "[EVAL-XXX] "
labels: enhancement
---

## Decision

Which decision will the evidence inform? Give one failure example and its impact.

## Design

- Baseline and candidate
- Data, source, permissions and split
- Variables held constant and what changes
- Metrics, thresholds and treatment of invalid or missing responses

## Acceptance criteria

- [ ] Define measurable outcomes before running the experiment.
- [ ] Include a regression test and a passing control.
- [ ] Provide a repeatable command, results and limitations.
- [ ] Link the reviewed PR and verify the merge on main.
