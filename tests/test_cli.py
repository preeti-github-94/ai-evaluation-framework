import hashlib
import json

import pytest

from release_eval import main


@pytest.fixture
def inputs(tmp_path):
    cases = tmp_path / "cases.json"
    cases.write_text(
        json.dumps(
            [
                {"id": "a", "input": "private", "reference": 1},
                {"id": "b", "input": None, "reference": 2},
            ]
        )
    )
    digest = hashlib.sha256(cases.read_bytes()).hexdigest()
    for name, outputs in [("candidate", {"a": 1, "b": 0}), ("baseline", {"a": 1, "b": 2})]:
        (tmp_path / name).write_text(json.dumps({"dataset_sha256": digest, "outputs": outputs}))
    return [
        "--cases",
        str(cases),
        "--predictions",
        str(tmp_path / "candidate"),
        "--baseline",
        str(tmp_path / "baseline"),
        "--metric",
        "exact",
    ]


@pytest.mark.parametrize(
    "args,code,verdict",
    [([], 0, None), (["--minimum", "0.5"], 0, True), (["--minimum", "0.6"], 1, False)],
)
def test_report_and_optional_gate(inputs, args, code, verdict, capsys):
    assert main(inputs + args) == code
    raw = capsys.readouterr().out
    assert "private" not in raw
    result = json.loads(raw)
    assert result["passed"] is verdict
    assert result["mean_score"] == 0.5
    assert result["baseline_mean"] == 1
    assert result["cases"][1] == {"id": "b", "score": 0, "baseline_score": 1}


@pytest.mark.parametrize(
    "invalid",
    [
        "{}",
        "[{}]",
        '[{"id":"a","input":NaN}]',
        '[{"id":"a","input":1e999}]',
        '[{"id":"a","id":"b","input":0}]',
    ],
)
def test_bad_inputs(inputs, invalid, tmp_path, capsys):
    (tmp_path / "cases.json").write_text(invalid)
    with pytest.raises(SystemExit) as err:
        main(inputs)
    assert err.value.code == 2
    assert not capsys.readouterr().out


def test_replay_rejects_changed_dataset(inputs, tmp_path, capsys):
    path = tmp_path / "cases.json"
    path.write_text(path.read_text() + "\n")
    with pytest.raises(SystemExit) as err:
        main(inputs)
    assert err.value.code == 2
    assert "SHA-256" in capsys.readouterr().err
