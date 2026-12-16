"""Exercise the public HTTP contract without a Cangjie installation."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch

from sandbox.app import DEFAULT_SDK, TESTS, app
from sandbox import datasets, runner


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
        self.compile.assert_called_once_with("func f() {}\n" + TESTS["HumanEval"][0][0], 8, DEFAULT_SDK)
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
        tests = TESTS["ClassEval"][0]
        self.compile.side_effect = [
            subprocess.TimeoutExpired("cjc", 7),
            completed(1, "", "error: syntax"),
            *[completed() for _ in tests[2:]],
        ]
        result = self.post("evaluate_classeval", id=0, timeout=7, solution="class A {}")
        self.assertEqual(self.compile.call_args_list, [call("class A {}\n" + t, 7, DEFAULT_SDK) for t in tests])
        self.assertFalse(result["passed"])
        self.assertTrue(result["main_function_passed"])
        self.assertEqual(result["failure_kind"], "timeout")
        self.assertEqual(result["message"], "")
        self.assertEqual(result["run_result"]["failure_kind"][:2], ["timeout", "compile_error"])
        self.assertEqual(result["run_result"]["return_code"][:2], [None, 1])

    def test_raw_code_does_not_add_tests(self):
        result = self.post("run_code", timeout=2, solution="main() {}")
        self.compile.assert_called_once_with("main() {}", 2, DEFAULT_SDK)
        self.assertNotIn("passed", result)
        self.assertEqual(result["output"], "ok")

    @patch("sandbox.app.STDX_VERSIONS", {})
    @patch("sandbox.app.DEFAULT_SDK", "1.0.0")
    @patch("sandbox.app.SDK_VERSIONS", ("1.0.0", "1.2.1"))
    def test_sdk_selection_is_request_local_and_applies_to_every_group(self):
        self.assertEqual(self.client.get("/versions").get_json(), {
            "default": "1.0.0", "versions": ["1.0.0", "1.2.1"],
        })
        data = dict(timeout=5, solution="code", sdk_version="1.2.1")
        result = self.client.post("/evaluate_classeval", json=dict(data, id=0))
        self.assertEqual(result.headers["X-Cangjie-Version"], "1.2.1")
        self.assertEqual(self.compile.call_args_list, [
            call("code\n" + test, 5, "1.2.1") for test in TESTS["ClassEval"][0]
        ])
        self.post("evaluate_humaneval", id=0, **data)
        self.assertEqual(self.compile.call_args.args[-1], "1.2.1")
        result = self.client.post("/run_code", json=dict(timeout=5, solution="code"))
        self.assertEqual(result.headers["X-Cangjie-Version"], "1.0.0")
        self.compile.assert_called_with("code", 5, "1.0.0")

    @patch("sandbox.app.SDK_VERSIONS", ("1.0.1", "1.2.1"))
    @patch("sandbox.app.STDX_VERSIONS", {"1.0.1": "1.0.1.2", "1.2.1": "1.2.1.1"})
    def test_paired_stdx_version(self):
        versions = self.client.get("/versions").get_json()
        self.assertEqual(versions["stdx"]["1.0.1"], "1.0.1.2")
        result = self.client.post(
            "/run_code", json=dict(solution="main() {}", timeout=30, sdk_version="1.2.1")
        )
        self.assertEqual(result.headers["X-Cangjie-Stdx-Version"], "1.2.1.1")

    @patch("sandbox.app.SDK_VERSIONS", ("1.0.0",))
    def test_unknown_sdk_never_falls_back(self):
        for version in ["1.2.1", "../1.0.0", "", None, ["1.0.0"], 1]:
            result = self.post("run_code", timeout=5, solution="", sdk_version=version)
            self.assertEqual(result["failure_kind"], "bad_request")
        self.compile.assert_not_called()

    @patch("sandbox.app.DEFAULT_SDK", "1.0.0")
    def test_warning_output_is_opt_in_and_does_not_change_scoring(self):
        self.compile.return_value = completed(stdout="no failures")
        self.compile.return_value.warnings = ("warning: unused variable:'error'",)
        args = dict(id=0, solution="func f() {}\n", timeout=30)
        plain = self.post("evaluate_humaneval", **args)
        detailed = self.post("evaluate_humaneval", include_warnings=True, **args)
        self.assertTrue(plain["passed"])
        self.assertEqual(detailed["run_result"].pop("warnings"), [["warning: unused variable:'error'"]])
        self.assertEqual(plain, detailed)
        self.assertEqual(self.compile.call_args.args[0], "func f() {}\n" + TESTS["HumanEval"][0][0])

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

    def test_legacy_classeval_request_uses_the_same_integer_key(self):
        args = dict(solution="class A {}", timeout=7)
        expected = self.post("evaluate_classeval", id=48, **args)
        calls = self.compile.call_args_list
        self.assertTrue(expected["passed"])
        self.assertEqual(len(calls), len(TESTS["ClassEval"][48]))
        self.compile.reset_mock()
        self.assertEqual(self.post("evaluate_classeval", id="48", **args), expected)
        self.assertEqual(self.compile.call_args_list, calls)

    def test_invalid_request_never_invokes_compiler(self):
        for route in ("evaluate_humaneval", "evaluate_classeval"):
            for wrong_id in (True, False, 0.0, -1, 999, None, "", "048", "ClassEval_0", [], {}):
                with self.subTest(route=route, task_id=wrong_id):
                    result = self.post(route, id=wrong_id, timeout=5, solution="")
                    self.assertEqual(result["failure_kind"], "missing_dataset_item")
                    self.assertFalse(result["passed"])
                    self.assertTrue(all(v is None for v in result["run_result"].values()))
        result = self.post("run_code", solution="")
        self.assertEqual(result["failure_kind"], "bad_request")
        self.assertIsNone(result["output"])
        self.compile.assert_not_called()


class RunnerTests(unittest.TestCase):
    def test_image_default_and_override(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, {"CANGJIE_SDK_ROOT": tmp, "CANGJIE_VERSION": ""}
        ):
            root = Path(tmp)
            for version in ["1.0.0", "1.2.1", "unrelated"]:
                sdk = root / version / "cangjie"
                sdk.mkdir(parents=True)
                (sdk / "envsetup.sh").touch()
            (root / "default").write_text("1.2.1")
            self.assertEqual(runner.installed_sdks(), (("1.0.0", "1.2.1"), "1.2.1"))
            os.environ["CANGJIE_VERSION"] = "1.0.0"
            self.assertEqual(runner.installed_sdks()[1], "1.0.0")
            os.environ["CANGJIE_VERSION"] = "1.1.5"
            with self.assertRaisesRegex(ValueError, "not installed"):
                runner.installed_sdks()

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

    def test_compiler_log_does_not_override_exit_status(self):
        def compile_error(args, **kwargs):
            log = Path(args[2]) / "compiler.log"
            log.write_text("warning: unused import\nerror: invalid syntax\nTest failed!")
            return completed(1, "", log.read_text())

        with patch.object(subprocess, "run", side_effect=compile_error):
            result = runner.run_case("broken", 10, "1.0.0")
        self.assertEqual(result.failure_kind, "compile_error")
        self.assertEqual(result.warnings, ("warning: unused import",))

    def test_temporary_source_is_removed_on_timeout(self):
        def timeout(args, **kwargs):
            self.source = Path(args[2]) / "main.cj"
            self.assertTrue(Path(args[1]).is_file())
            self.assertEqual(self.source.read_text(encoding="utf-8"), "// 仓颉")
            raise subprocess.TimeoutExpired(args, kwargs["timeout"])

        with patch.object(subprocess, "run", side_effect=timeout):
            self.assertEqual(runner.run_case("// 仓颉", 1).failure_kind, "timeout")
        self.assertFalse(self.source.parent.exists())

    def test_loader_requires_integer_task_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.jsonl"
            for invalid in ("48", "ClassEval_48", 48.0, -1, True, None):
                path.write_text(json.dumps({"id": invalid, "test": "test"}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "invalid task ID"):
                    datasets.load_tests(path)

    def test_loader_rejects_duplicate_ids_and_empty_test_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.jsonl"
            row = json.dumps({"id": 0, "test": ["test"]}) + "\n"
            path.write_text(row * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate task ID"):
                datasets.load_tests(path)
            path.write_text('{"id":1,"test":[]}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid tests"):
                datasets.load_tests(path)
