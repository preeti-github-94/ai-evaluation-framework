import ast
from pathlib import Path

import pytest

import framework
from framework import Case, evaluate, predict


def test_predict_sees_only_inputs():
    seen = []

    def model(value):
        seen.append(value)
        return 1

    cases = [Case("a", {"x": 1}, "hidden"), Case("b", [2], "hidden")]
    assert predict(cases, model) == {"a": 1, "b": 1}
    assert seen == [{"x": 1}, [2]]


@pytest.mark.parametrize("cases", [[], [Case("", 1)], [Case(3, 1)], [Case("a", 1), Case("a", 2)]])
def test_invalid_suite_rejected_before_inference(cases):
    with pytest.raises(ValueError):
        predict(cases, lambda _: pytest.fail("unexpected inference"))


def test_reference_free_custom_metric_and_baseline():
    cases = [Case("b", 0), Case("a", 1)]
    result = evaluate(
        cases,
        {"a": 0.25, "b": 0.75},
        metric="custom",
        scorer=lambda case, output: output,
        baseline={"a": 1, "b": 1},
    )
    assert [c.score for c in result.cases] == [0.75, 0.25]
    assert result.mean_score == 0.5
    assert result.baseline_mean == 1
    assert result.passed is None


@pytest.mark.parametrize("bad", [-1, 1.1, float("inf"), float("nan"), True, "1"])
def test_invalid_scores_and_limits(bad):
    with pytest.raises(ValueError, match="Score"):
        evaluate([Case("a", 1)], {"a": 0}, metric="custom", scorer=lambda *_: bad)
    with pytest.raises(ValueError, match="Minimum"):
        evaluate([Case("a", 1)], {"a": 0}, metric="custom", scorer=lambda *_: 1, minimum=bad)


@pytest.mark.parametrize("outputs,baseline", [({}, None), ({"a": 0, "b": 1}, None), ({"a": 0}, {})])
def test_unmatched_ids(outputs, baseline):
    with pytest.raises(ValueError, match="IDs"):
        evaluate([Case("a", 1)], outputs, metric="custom", scorer=lambda *_: 1, baseline=baseline)


def test_framework_does_not_import_eval_layer():
    for path in Path(framework.__file__).parent.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, (ast.ImportFrom, ast.Import)):
                names = [a.name for a in node.names]
                if isinstance(node, ast.ImportFrom):
                    names.append(node.module or "")
                assert all("evals" not in name.split(".") for name in names), path
