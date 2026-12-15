"""Exercise the public HTTP contract without a Cangjie installation."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch

from CangjieBench.app import TESTS, app
from CangjieBench.sandbox import datasets, runner


def completed(code=0, stdout="ok", stderr=""):
    return subprocess.CompletedProcess(["bash"], code, stdout, stderr)


class SandboxTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        compiler = patch.object(runner, "compile_and_run", return_value=completed())
        self.compile = compiler.start()
        self.addCleanup(compiler.stop)

    def post(self, route, **fields):
        response = self.client.post("/" + route, json=fields)
        self.assertEqual(response.status_code, 200)
        return response.get_json()

    def test_humaneval_appends_exact_test_and_strips_ansi(self):
        self.compile.return_value = completed(stdout="\x1b[32mok\x1b[0m", stderr="warning")
        result = self.post("evaluate_humaneval", id=0, timeout=8, solution="func f() {}")
        self.compile.assert_called_once_with("func f() {}\n" + TESTS["HumanEval"][0][0], 8)
        self.assertEqual(
            result,
            {
                "passed": True,
                "message": "",
                "failure_kind": "passed",
                "run_result": {
                    "status": [True],
                    "failure_kind": ["passed"],
                    "return_code": [0],
                    "stdout": ["ok"],
                    "stderr": [None],
                },
            },
        )

    def test_classeval_keeps_running_and_reports_first_failure_and_last_status(self):
        tests = TESTS["ClassEval"]["0"]
        self.compile.side_effect = [
            subprocess.TimeoutExpired("cjc", 7),
            completed(1, "", "error: syntax"),
            *[completed() for _ in tests[2:]],
        ]
        result = self.post("evaluate_classeval", id="0", timeout=7, solution="class A {}")
        self.assertEqual(self.compile.call_args_list, [call("class A {}\n" + t, 7) for t in tests])
        self.assertFalse(result["passed"])
        self.assertTrue(result["main_function_passed"])
        self.assertEqual(result["failure_kind"], "timeout")
        self.assertEqual(result["message"], "")
        self.assertEqual(result["run_result"]["failure_kind"][:2], ["timeout", "compile_error"])
        self.assertEqual(result["run_result"]["return_code"][:2], [None, 1])

    def test_raw_code_does_not_add_tests(self):
        result = self.post("run_code", timeout=2, solution="main() {}")
        self.compile.assert_called_once_with("main() {}", 2)
        self.assertNotIn("passed", result)
        self.assertEqual(result["output"], "ok")

    def test_single_run_failures(self):
        self.compile.side_effect = subprocess.TimeoutExpired("cjc", 1)
        result = self.post("evaluate_humaneval", id=1, timeout=1, solution="")
        self.assertEqual(result["message"], "error: compile and run timeout")
        self.assertEqual(result["run_result"]["status"], [False])
        self.compile.side_effect = None
        self.compile.return_value = completed(1, "", "\x1b[31merror: oops\x1b[0m")
        result = self.post("run_code", timeout=2, solution="")
        self.assertIsNone(result["output"])
        self.assertEqual(result["message"], "error: error: oops")

    def test_invalid_request_never_invokes_compiler(self):
        for route, wrong_id in [("evaluate_humaneval", "0"), ("evaluate_classeval", 0)]:
            result = self.post(route, id=wrong_id, timeout=5, solution="")
            self.assertEqual(result["failure_kind"], "missing_dataset_item")
            self.assertFalse(result["passed"])
            self.assertTrue(all(v is None for v in result["run_result"].values()))
        result = self.post("run_code", solution="")
        self.assertEqual(result["failure_kind"], "bad_request")
        self.assertIsNone(result["output"])
        self.compile.assert_not_called()


class RunnerTests(unittest.TestCase):
    def test_classification_precedence(self):
        for code, stdout, stderr, kind in [
            (1, "FAIL", "error", "test_failure"),
            (1, "", "Test failed!", "test_failure"),
            (1, "", "Error: invalid", "compile_error"),
            (1, "", "Exception: bad input", "runtime_exception"),
            (2, "", "", "nonzero_exit"),
            (0, "", "warning", "passed"),
        ]:
            with self.subTest(kind=kind):
                self.assertEqual(runner.classify(code, stdout, stderr), kind)

    def test_temporary_source_is_removed_on_timeout(self):
        def timeout(args, **kwargs):
            self.source = Path(args[-1]) / "main.cj"
            self.assertTrue(Path(args[1]).is_file())
            self.assertEqual(self.source.read_text(encoding="utf-8"), "// 仓颉")
            raise subprocess.TimeoutExpired(args, kwargs["timeout"])

        with patch.object(subprocess, "run", side_effect=timeout):
            self.assertEqual(runner.run_case("// 仓颉", 1).failure_kind, "timeout")
        self.assertFalse(self.source.parent.exists())

    def test_loader_rejects_duplicate_ids_and_empty_test_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.jsonl"
            row = json.dumps({"id": "0", "test": ["test"]}) + "\n"
            path.write_text(row * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate task ID"):
                datasets.load_tests(path)
            path.write_text('{"id":"1","test":[]}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid tests"):
                datasets.load_tests(path)
