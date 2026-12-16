"""Checks for multi-SDK Harbor scoring and the full-run comparison."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.compare_evaluations import check_pair, read_results

VERIFY = Path(__file__).resolve().parents[1] / "sandbox/verify.py"


class AlignmentTests(unittest.TestCase):
    def test_verifier_runs_all_groups_and_keeps_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sdk = root / "1.0.0/cangjie"
            sdk.mkdir(parents=True)
            (root / "default").write_text("1.0.0")
            # Exercise the adapter, shell and classifier without downloading an SDK in CI.
            (sdk / "envsetup.sh").write_text("""cjc() {
    echo "warning: unused variable:'error'" >&2
    printf '#!/bin/bash\\n' >main
    cat main.cj >>main
    chmod +x main
}
""")
            tests = root / "tests"
            tests.mkdir()
            (root / "main.cj").write_text("answer=42")
            (tests / "test_00.cj").write_text("echo 'Test failed!'")
            (tests / "test_01.cj").write_text('test "$answer" = 42')
            logs = root / "logs"
            command = [sys.executable, VERIFY, root / "main.cj", tests, logs]
            env = dict(os.environ, CANGJIE_SDK_ROOT=tmp, CANGJIE_VERSION="1.0.0")
            for expected in ("0", "1"):
                subprocess.run(command, env=env, check=True, capture_output=True)
                self.assertEqual((logs / "reward.txt").read_text().strip(), expected)
                report = json.loads((logs / "groups.json").read_text())
                self.assertEqual(report["version"], "1.0.0")
                groups = report["groups"]
                self.assertEqual(len(groups), 2)
                self.assertEqual(groups[1]["failure_kind"], "passed")
                self.assertEqual(groups[1]["warnings"], ["warning: unused variable:'error'"])
                (tests / "test_00.cj").write_text("echo 'no failures'")

    @unittest.skipUnless(shutil.which("cjc"), "requires an active Cangjie SDK")
    def test_wrong_results_and_missing_exceptions_are_rejected(self):
        base = VERIFY.parents[1] / "datasets/classeval/cangjie"
        bad_answers = [
            (24, 0, "c1.real + c2.real", "c1.real - c2.real"),
            (39, 4, 'throw Exception("Unexpected operator: ${current_op}")', "return first_value"),
            (93, 2, 'throw Exception("At least one of the passed lists is empty.")', "return 0.0"),
        ]
        for group in (0, 1):
            bad_answers.append((
                57, group,
                'throw Exception("the input must be a tuple([0,...,1,...],Int64) or a iteration of list of tuple")',
                'return (0.0, ArrayList<Float64>())',
            ))
        for task, group, old, new in bad_answers:
            with self.subTest(task=task, group=group), tempfile.TemporaryDirectory() as tmp:
                solution = (base / f"solutions/{task}.cj").read_text()
                self.assertIn(old, solution)
                tests = (base / f"tests/{task}/{group}.cj").read_text()
                Path(tmp, "main.cj").write_text(solution.replace(old, new) + "\n" + tests)
                compile_result = subprocess.run(
                    ["cjc", "-j", "1", "main.cj", "-o", "main"],
                    cwd=tmp, capture_output=True, text=True, timeout=60,
                )
                self.assertEqual(compile_result.returncode, 0, compile_result.stderr)
                run = subprocess.run(["./main"], cwd=tmp, capture_output=True, text=True, timeout=30)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("Test failed!", run.stderr)

    def test_comparison_rejects_incomplete_or_different_results(self):
        row = dict(stdx="1.0.0.1", groups=1, passed=True, outcomes=["passed"],
                   warnings=[[]], return_codes=[0])
        check_pair(row, row, 1, "1.0.0.1")
        for field, value in [
            ("stdx", None), ("groups", 0), ("passed", False), ("outcomes", ["test_failure"]),
            ("return_codes", [1]), ("warnings", []), ("warnings", [["warning: unused import"]]),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_pair(row, {**row, field: value}, 1, "1.0.0.1")

    def test_duplicate_is_not_counted_as_another_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run.jsonl"
            legacy = '{"version":"1.2.1","suite":"ClassEval","id":"1"}\n'
            path.write_text(legacy)
            rows = read_results(path)
            self.assertEqual(rows["1.2.1", "ClassEval", 1]["id"], 1)
            path.write_text(legacy + '{"version":"1.2.1","suite":"ClassEval","id":1}\n')
            with self.assertRaisesRegex(ValueError, "duplicate"):
                read_results(path)

    def test_boolean_and_float_ids_cannot_match_integers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run.jsonl"
            for value in (True, 1.0, -1):
                path.write_text(json.dumps(dict(version="1.2.1", suite="ClassEval", id=value)))
                with self.assertRaisesRegex(ValueError, "invalid task ID"):
                    read_results(path)
