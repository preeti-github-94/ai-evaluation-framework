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


def test_config_and_flags_are_equivalent(inputs, tmp_path, monkeypatch, capsys):
    config = tmp_path / "run.json"
    config.write_text(
        json.dumps(
            {
                "cases": "cases.json",
                "predictions": "candidate",
                "baseline": "baseline",
                "metric": "exact",
                "minimum": 0.5,
            }
        )
    )
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    assert main(inputs + ["--minimum", "0.5"]) == 0
    expected = capsys.readouterr().out
    assert main(["--config", str(config)]) == 0
    assert capsys.readouterr().out == expected
    assert main(["--config", str(config), "--minimum", "0.9"]) == 1
    assert json.loads(capsys.readouterr().out)["passed"] is False


def test_partial_config_and_relative_cli_override(inputs, tmp_path, monkeypatch, capsys):
    config = tmp_path / "run.json"
    config.write_text(json.dumps({"cases": "cases.json", "predictions": "missing", "minimum": 1}))
    work = tmp_path / "work"
    work.mkdir()
    (work / "run").write_bytes((tmp_path / "candidate").read_bytes())
    monkeypatch.chdir(work)
    assert (
        main(
            [
                "--config",
                "../run.json",
                "--predictions",
                "run",
                "--metric",
                "exact",
                "--minimum",
                "0",
            ]
        )
        == 0
    )
    result = json.loads(capsys.readouterr().out)
    assert result["minimum"] == 0
    assert result["baseline_mean"] is None


@pytest.mark.parametrize(
    "raw,message",
    [
        ("[]", "JSON object"),
        ("{", "property name"),
        ('{"metric":"exact","metric":"exact"}', "Duplicate"),
        ('{"minimun":0.8}', "Unknown"),
        ("{}", "cases"),
        ('{"cases":"x"}', "predictions"),
        ('{"cases":"x","predictions":"y","metric":"unregistered"}', "metric"),
    ],
)
def test_bad_config_rejected_before_loading_cases(tmp_path, raw, message, capsys):
    config = tmp_path / "bad.json"
    config.write_text(raw)
    with pytest.raises(SystemExit) as err:
        main(["--config", str(config)])
    output = capsys.readouterr()
    assert err.value.code == 2
    assert not output.out
    assert message in output.err
