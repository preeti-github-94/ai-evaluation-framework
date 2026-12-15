# Contributing

Start with an issue, define the behavior and acceptance criteria, then create a branch from current main. For each change, review the local implementation and test evidence before committing. Link the PR to its issue and verify the merged revision.

## Where changes belong

- Put reusable interfaces, validation and orchestration in src/framework. Keep domain labels, prompt text, metrics and concrete providers out of this layer.
- Put scoring rules in src/evals. Document the scale, reference requirements, valid inputs and failure behavior. Register CLI metrics in its __init__.py.
- Keep arguments and output formatting in src/release_eval.py.
- Keep test files directly in `tests/` and name them `test_<component>.py`. Use temporary inputs. Never commit private data, model weights, secrets or generated results.

## Local checks

Use Python 3.10+ and uv. Select .venv/bin/python in VS Code on macOS. Change project dependencies in pyproject.toml and run `uv lock` when needed. Review the resulting lockfile.

```bash
uv sync --locked
uv run --locked ruff check src tests
uv run --locked ruff format --check src tests
uv run --locked mypy
uv run --locked pytest -q
uv build
git diff --check
```

The CI workflow checks Python 3.10, 3.11 and 3.14. It installs the wheel outside the source tree. Before publishing a package, inspect both archives and confirm that only intended code, test and project files are present.
