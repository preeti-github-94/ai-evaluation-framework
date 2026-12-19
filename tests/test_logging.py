import hashlib
import json
import logging
from datetime import datetime, timedelta

import pytest

from evals import METRICS
from framework import Case, evaluate
from framework.errors import Problem, ValidationError
from release_eval import main


def run_args(tmp_path, *, with_reference=True):
    case = {"id": "sensitive-id", "input": "sensitive-prompt"}
    if with_reference:
        case["reference"] = "sensitive-reference"
    cases = tmp_path / "sensitive-cases.json"
    cases.write_text(json.dumps([case]))
    outputs = tmp_path / "sensitive-outputs.json"
    outputs.write_text(
        json.dumps(
            {
                "dataset_sha256": hashlib.sha256(cases.read_bytes()).hexdigest(),
                "outputs": {"sensitive-id": "sensitive-answer"},
            }
        )
    )
    return ["--cases", str(cases), "--predictions", str(outputs), "--metric", "exact"]


def read_events(stderr):
    assert "sensitive" not in stderr
    assert "Traceback" not in stderr
    events = [json.loads(line) for line in stderr.splitlines()]
    assert len({event["run_id"] for event in events}) == 1
    for event in events:
        assert datetime.fromisoformat(event["timestamp"]).utcoffset() == timedelta(0)
    return events


@pytest.mark.parametrize(
    "extra,code,passed",
    [([], 0, None), (["--minimum", "0"], 0, True), (["--minimum", "1"], 1, False)],
)
def test_logging_preserves_report_and_verdict(tmp_path, capsys, extra, code, passed):
    args = run_args(tmp_path) + extra
    assert main(args) == code
    quiet = capsys.readouterr()
    assert quiet.err == ""
    assert main([*args, "--log-level", "info"]) == code
    verbose = capsys.readouterr()
    assert quiet.out == verbose.out
    assert json.loads(verbose.out)["passed"] is passed
    events = read_events(verbose.err)
    assert [e["event"] for e in events] == ["run_started", "inputs_loaded", "run_completed"]
    assert all(e["level"] == "INFO" for e in events)
    assert events[1]["case_count"] == 1
    assert events[-1]["exit_code"] == code
    assert events[-1]["passed"] is passed


def test_invocations_are_isolated(tmp_path, capsys):
    root = logging.getLogger()
    before = (root.level, list(root.handlers))
    args = run_args(tmp_path) + ["--log-level", "info"]
    ids = set()
    for _ in range(2):
        main(args)
        events = read_events(capsys.readouterr().err)
        assert len(events) == 3
        ids.add(events[0]["run_id"])
    assert len(ids) == 2
    assert (root.level, list(root.handlers)) == before


@pytest.mark.parametrize(
    "args,stage,code",
    [
        (["--unknown", "sensitive-token"], "arguments", "ARGUMENTS"),
        (["--minimum", "sensitive-token"], "arguments", "ARGUMENTS"),
        (["--config", "sensitive-missing"], "configuration", "IO_ERROR"),
        (
            ["--cases", "sensitive-missing", "--predictions", "unused", "--metric", "exact"],
            "cases",
            "IO_ERROR",
        ),
    ],
)
def test_safe_errors(args, stage, code, capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as exc:
        main(args)
    out = capsys.readouterr()
    assert not out.out
    (event,) = read_events(out.err)
    assert event["event"] == "run_failed"
    assert event["level"] == "ERROR"
    assert event["stage"] == stage
    assert event["code"] == code
    assert event["exit_code"] == exc.value.code == 2


def test_unknown_configuration_does_not_echo_key_or_value(tmp_path, capsys):
    path = tmp_path / "sensitive-config"
    path.write_text('{"sensitive-key":"sensitive-value"}')
    with pytest.raises(SystemExit):
        main(["--config", str(path)])
    (event,) = read_events(capsys.readouterr().err)
    assert event["code"] == "UNKNOWN_SETTING"


def test_reference_failure_does_not_log_case_id(tmp_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main(run_args(tmp_path, with_reference=False) + ["--log-level", "info"])
    output = capsys.readouterr()
    assert not output.out
    event = read_events(output.err)[-1]
    assert (event["stage"], event["code"], exc.value.code) == ("scoring", "REFERENCE", 2)


def test_baseline_failure_identifies_file_role(tmp_path, capsys):
    path = tmp_path / "sensitive-baseline"
    path.write_text("{}")
    with pytest.raises(SystemExit):
        main(run_args(tmp_path) + ["--baseline", str(path)])
    (event,) = read_events(capsys.readouterr().err)
    assert (event["stage"], event["code"]) == ("baseline", "FINGERPRINT")


@pytest.mark.parametrize("error,code", [(RuntimeError, "INTERNAL_ERROR"), (OSError, "IO_ERROR")])
def test_unexpected_exception_is_not_a_threshold_failure(
    tmp_path, capsys, monkeypatch, error, code
):
    def broken(*args):
        raise error("sensitive-failure")

    monkeypatch.setitem(METRICS, "exact", broken)
    with pytest.raises(SystemExit) as exc:
        main(run_args(tmp_path))
    output = capsys.readouterr()
    assert not output.out
    (event,) = read_events(output.err)
    assert event["exit_code"] == exc.value.code == 3
    assert event["code"] == code
    assert event["stage"] == "scoring"


def test_library_caller_receives_exception_without_logging(capsys):
    with pytest.raises(ValidationError) as exc:
        evaluate([Case("a", 0)], {}, metric="exact", scorer=METRICS["exact"])
    assert isinstance(exc.value, ValueError)
    assert exc.value.problem is Problem.CANDIDATE_IDS
    assert capsys.readouterr() == ("", "")
