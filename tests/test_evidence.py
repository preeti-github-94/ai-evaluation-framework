import json
import tempfile
import unittest
from pathlib import Path

from experiments.evidence import MODELS, SUITES, replay
from release_eval.core import DATA, data_id, load_cases


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for suite in SUITES:
            cases = load_cases(DATA / f"{suite}.csv")
            (self.root / suite).mkdir()
            for role, model in MODELS.items():
                run = {"name": model, "dataset": data_id(cases),
                       "outputs": {c.id: c.expected for c in cases},
                       "settings": {"model": model, "temperature": 0, "max_tokens": 16}}
                (self.root / suite / f"{role}.json").write_text(json.dumps(run))

    def change(self, edit):
        path = self.root / "challenge" / "candidate.json"
        run = json.loads(path.read_text())
        edit(run)
        path.write_text(json.dumps(run))

    def test_results_stay_separate(self):
        self.change(lambda r: r["outputs"].update({"EDGE-02": "ALLOW"}))
        results, inputs = replay(self.root)
        self.assertEqual(len(inputs), 4)
        self.assertEqual(results["scenarios"]["verdict"], "PASS")
        self.assertEqual(results["challenge"]["verdict"], "BLOCK")
        self.assertEqual(results["challenge"]["candidate"]["critical_found"], 3)

    def test_wrong_model_or_decoding_rejected(self):
        self.change(lambda r: r["settings"].update({"temperature": 0.7}))
        with self.assertRaisesRegex(ValueError, "settings"):
            replay(self.root)
        self.change(lambda r: r.update({"name": MODELS["baseline"],
                                        "settings": {"model": MODELS["baseline"],
                                                     "temperature": 0, "max_tokens": 16}}))
        with self.assertRaisesRegex(ValueError, "model"):
            replay(self.root)

    def test_incomplete_run_rejected(self):
        self.change(lambda r: r["outputs"].pop("EDGE-01"))
        with self.assertRaisesRegex(ValueError, "IDs"):
            replay(self.root)
