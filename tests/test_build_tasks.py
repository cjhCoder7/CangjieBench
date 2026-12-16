"""Small source trees keep generation and drift checks independent of the release data."""

import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from tools import build_tasks


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for suite, files in [
            ("HumanEval", ["Prompts/2.txt", "Solutions/2.cj", "Tests/2.cj"]),
            ("ClassEval", ["Prompts/55.cj", "Solutions/55.cj", "Tests/55/10.cj", "Tests/55/3.cj"]),
        ]:
            for name in files:
                path = self.root / "CangjieBench" / suite / "Cangjie" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                content = "import std.math.abs\n\nfunc f() {}" if "Solutions" in name else name
                path.write_text(content, encoding="utf-8")

    def test_generation_and_read_only_drift_check(self):
        with redirect_stdout(StringIO()):
            outputs = build_tasks.build(self.root)
            self.assertTrue(build_tasks.sync(self.root, outputs))
            self.assertFalse((self.root / "CangjieBench-harbor").exists())
            self.assertEqual(build_tasks.sync(self.root, outputs, write=True), [])
            self.assertEqual(build_tasks.sync(self.root, outputs), [])

        human = json.loads(outputs[Path("CangjieBench/HumanEval_Cangjie.jsonl")])
        self.assertEqual((human["id"], human["test"]), (2, "Tests/2.cj"))
        cls = json.loads(outputs[Path("CangjieBench/ClassEval_Cangjie.jsonl")])
        self.assertEqual(cls["id"], "55")
        self.assertEqual(cls["test"], ["Tests/55/3.cj", "Tests/55/10.cj"])
        task = self.root / "CangjieBench-harbor/classeval-55"
        self.assertIn("test_group_count = 2", (task / "task.toml").read_text())
        test = task / "tests/test_00.cj"
        self.assertEqual(test.read_text(), "import std.math.abs\n\nTests/55/3.cj\n")
        if os.name == "posix":
            self.assertTrue(os.access(task / "solution/solve.sh", os.X_OK))
            self.assertTrue(os.access(task / "tests/test.sh", os.X_OK))

        test.write_text("local edit")
        extra = task / "tests/test_02.cj"
        extra.write_text("stale")
        problems = build_tasks.sync(self.root, outputs)
        self.assertEqual(len(problems), 2)
        self.assertEqual(test.read_text(), "local edit")
        with redirect_stdout(StringIO()):
            self.assertEqual(len(build_tasks.sync(self.root, outputs, write=True)), 1)
        self.assertEqual(extra.read_text(), "stale")

    def test_versioned_harbor_tasks_are_isolated(self):
        with redirect_stdout(StringIO()):
            original = build_tasks.build(self.root)
            variants = build_tasks.build(self.root, "1.2.1")
            target = self.root / "build/harbor/1.2.1"
            self.assertEqual(build_tasks.sync(target, variants, write=True), [])
            self.assertEqual(build_tasks.sync(target, variants), [])
        self.assertFalse((self.root / build_tasks.HARBOR).exists())
        for path, content in variants.items():
            self.assertTrue(path.is_relative_to(build_tasks.HARBOR))
            if path.name == "Dockerfile":
                self.assertIn("FROM cangjie-toolchain:local", content)
                self.assertIn("/opt/cangjie/1.2.1/cangjie", content)
                self.assertIn("cjhcoder7/cangjiebench:1.0.0", original[path])
            elif path.name == "test.sh":
                self.assertIn("/opt/bench/sandbox/verify.py", content)
                self.assertNotIn("cjc ", content)
            elif path.name.startswith("test_"):
                # Import scope and whitespace match the JSONL test, even for ClassEval.
                suite = "ClassEval" if "classeval-" in str(path) else "HumanEval"
                row = json.loads(original[Path(f"CangjieBench/{suite}_Cangjie.jsonl")])
                test = row["test"]
                if isinstance(test, list):
                    test = test[int(path.stem.split("_")[1])]
                self.assertEqual(content, test)
            else:
                self.assertEqual(content, original[path])

    def test_incomplete_source_is_reported(self):
        folder = self.root / "CangjieBench/HumanEval/Cangjie"
        (folder / "Prompts/3.txt").write_text("unpaired")
        with self.assertRaisesRegex(ValueError, "Solutions.*3"):
            list(build_tasks.source_records(folder, "HumanEval"))
