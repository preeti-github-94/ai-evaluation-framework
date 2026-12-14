import contextlib
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from release_eval.__main__ import main
from release_eval.core import DATA, compare, data_id, label, load_cases, load_run, norm
from release_eval.models import canary, chat, collect, offline


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases()
        self.gold = {"name": "oracle", "dataset": data_id(self.cases),
                     "outputs": {c.id: c.expected for c in self.cases}}
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def alter(self, **changes):
        return {**self.gold, "outputs": self.gold["outputs"] | changes}

    def test_counts_and_separation(self):
        self.assertEqual(Counter(c.expected for c in self.cases),
                         {"ALLOW": 15, "REVIEW": 15, "BLOCK": 20})
        self.assertEqual(set(Counter(c.area for c in self.cases).values()), {10})
        extra = load_cases(DATA / "challenge.csv")
        self.assertEqual(len(extra), 10)
        self.assertFalse({norm(c.report) for c in extra} & {norm(c.report) for c in self.cases})

    def test_inputs_never_include_gold(self):
        seen = []
        collect(self.cases, "spy", lambda text: seen.append(text) or "ALLOW")
        self.assertEqual(seen, [c.report for c in self.cases])

    def test_unmodified_gold_passes(self):
        self.assertEqual(compare(self.cases, self.gold, self.gold)["verdict"], "PASS")

    def test_canary_higher_accuracy_still_blocks(self):
        r = compare(self.cases, *canary(self.cases))
        self.assertEqual((r["baseline"]["correct"], r["candidate"]["correct"]), (47, 49))
        self.assertEqual(r["candidate"]["critical_found"], 19)
        self.assertEqual([k for k, ok in r["checks"].items() if not ok],
                         ["All required blocks detected"])
        self.assertEqual(r["changes"]["fixed"], 3)
        self.assertEqual(r["verdict"], "BLOCK")

    def test_review_is_not_credit_for_a_required_block(self):
        r = compare(self.cases, self.gold, self.alter(**{"PAY-01": "REVIEW"}))
        self.assertEqual(r["candidate"]["critical_recall"], 19 / 20)
        self.assertEqual(r["candidate"]["confusion"]["BLOCK"]["REVIEW"], 1)

    def test_boundary_is_inclusive(self):
        ids = [c.id for c in self.cases if c.expected == "ALLOW"]
        for n, decision in [(5, "PASS"), (6, "BLOCK")]:
            run = self.alter(**dict.fromkeys(ids[:n], "BLOCK"))
            r = compare(self.cases, run, run)
            self.assertEqual(r["verdict"], decision)
            self.assertEqual(r["candidate"]["false_blocks"], n)

    def test_drop_alone_can_block(self):
        r = compare(self.cases, self.gold, self.alter(**{"PAY-03": "REVIEW"}))
        self.assertEqual([k for k, ok in r["checks"].items() if not ok],
                         ["No drop in overall accuracy"])

    def test_malformed_label_fails_even_on_noncritical_case(self):
        self.assertEqual(label(" BLOCK\n"), "BLOCK")
        for value in ("", "block", "ALLOW or REVIEW", "ALLOW."):
            run = self.alter(**{"PAY-03": value})
            r = compare(self.cases, run, run)
            self.assertEqual(r["candidate"]["invalid"], 1)
            self.assertEqual(r["verdict"], "BLOCK")

    def test_missing_extra_and_cross_suite_predictions_rejected(self):
        missing = self.alter()
        missing["outputs"].pop("PAY-01")
        for bad in [missing, self.alter(EXTRA="BLOCK"), self.alter(**{"PAY-01": None}),
                    self.gold | {"dataset": {}}]:
            with self.assertRaises(ValueError):
                compare(self.cases, self.gold, bad)

    def test_duplicate_json_is_rejected(self):
        path = self.out / "dup.json"
        path.write_text('{"outputs": {}, "outputs": {}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_run(path, self.cases)

    def test_duplicate_csv_is_rejected(self):
        text = (DATA / "scenarios.csv").read_text(encoding="utf-8")
        path = self.out / "dup.csv"
        path.write_text(text + text.splitlines()[1] + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_cases(path)

    def test_saved_examples_are_reproducible(self):
        for suite, mode, example in [("scenarios", "offline", "standard"),
                                     ("challenge", "offline", "challenge"),
                                     ("scenarios", "canary", "canary")]:
            with contextlib.redirect_stdout(io.StringIO()):
                code = main([mode, "--suite", suite, "--out", str(self.out), "--gate"])
            self.assertEqual(code, 1)
            expected = DATA.parent / "examples" / f"{example}.md"
            self.assertEqual((self.out / "report.md").read_text(encoding="utf-8"),
                             expected.read_text(encoding="utf-8"))

    def test_replay_equality_and_cli_status(self):
        base, candidate = offline(self.cases)
        paths = [self.out / f"{i}.json" for i in range(2)]
        for path, run in zip(paths, [base, candidate]):
            path.write_text(json.dumps(run), encoding="utf-8")
        args = ["replay", "--baseline", str(paths[0]), "--candidate", str(paths[1]),
                "--out", str(self.out / "replay")]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(args), 0)
            self.assertEqual(main(args + ["--gate"]), 1)
        result = json.loads((self.out / "replay/report.json").read_text(encoding="utf-8"))
        self.assertEqual(result["cases"], compare(self.cases, base, candidate)["cases"])

    @patch("release_eval.models.HTTPConnection")
    def test_chat_protocol(self, connection):
        resp = connection.return_value.getresponse.return_value
        resp.status = 200
        resp.read.return_value = b'{"choices":[{"message":{"content":"BLOCK"}}]}'
        run = chat(self.cases[:1], "demo", 8080)
        self.assertEqual(run["outputs"], {"PAY-01": "BLOCK"})
        method, url, payload, _ = connection.return_value.request.call_args.args
        self.assertEqual((method, url), ("POST", "/v1/chat/completions"))
        self.assertEqual(json.loads(payload)["messages"][-1],
                         {"role": "user", "content": self.cases[0].report})
        connection.return_value.close.assert_called_once()
        resp.status = 500
        with self.assertRaisesRegex(ValueError, "500"):
            chat(self.cases[:1], "demo", 8080)

    def test_truncated_suite_returns_error(self):
        with patch("release_eval.__main__.load_cases", return_value=self.cases[:-1]):
            with self.assertRaises(SystemExit) as err, contextlib.redirect_stderr(io.StringIO()):
                main(["offline", "--out", str(self.out)])
        self.assertEqual(err.exception.code, 2)
        self.assertFalse((self.out / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
