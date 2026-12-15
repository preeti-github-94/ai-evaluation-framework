# Contributing

## From question to change

Start with a GitHub issue. Agree on a concrete failure, acceptance criteria and how to measure them. Reuse the issue ID in the branch and PR title. For example, use `feature/EVAL-001-llm-comparison` for an experiment, `fix/` for a defect or `chore/` for maintenance.

1. Update a clean local `main` with `git pull --ff-only`, then create a branch with `git switch -c feature/EVAL-001-llm-comparison`.
2. Implement the change and add a test that would catch a regression. Keep input data synthetic or approved for public use. Exclude local paths, access tokens, model files and private traces.
3. Run the checks below **before committing**. Inspect `git status`, stage only intended paths, then review `git diff --cached` and `git diff --cached --check`.
4. Commit with a focused message such as `feat: compare triage decisions across two models`. Push the branch and open a PR against `main` with `Closes #<issue number>`.
5. Review the patch and its evidence. Resolve comments, rerun checks after changes and wait for both Python jobs. Squash merge the verified revision.
6. Update local `main`. Confirm the merged checks pass and the linked issue closed. Reproduce the report from the merged revision before sharing the results.

## Local checks

Run from the repository root with Python 3.10 or newer.

```bash
python3 -m unittest discover -s tests -v
python3 -m release_eval offline
python3 -m release_eval offline --suite challenge
status=0
python3 -m release_eval canary --gate || status=$?
test "$status" = 1
```

The canary deliberately misses a double charge. Exit 1 is the expected release block. Exit 2 indicates an input or execution error. A passing CI job establishes that the evaluator works as expected. The release verdict for a model is a separate decision.

## Evidence for a technical write-up

After merging, draft a short account of the business question, experiment, one concrete failure and the decision it changed. Include sample sizes, model versions, limitations and permanent links to the PR and report. Check all numbers against the merged files. Label injected faults explicitly and keep private data out of posts and visuals.
