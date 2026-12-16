"""Small source trees keep generation and drift checks independent of the release data."""

import json
import os
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tools import build_tasks


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for suite, files in [
            ("humaneval", ["prompts/2.txt", "solutions/2.cj", "tests/2.cj"]),
            ("classeval", ["prompts/55.cj", "solutions/55.cj", "tests/55/10.cj", "tests/55/3.cj"]),
        ]:
            for name in files:
                path = self.root / "datasets" / suite / "cangjie" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                content = "import std.math.abs\n\nfunc f() {}" if "solutions" in name else name
                path.write_text(content, encoding="utf-8")

    def test_generation_and_read_only_drift_check(self):
        with redirect_stdout(StringIO()):
            outputs = build_tasks.build(self.root)
            self.assertTrue(build_tasks.sync(self.root, outputs))
            self.assertFalse((self.root / "tasks").exists())
            self.assertEqual(build_tasks.sync(self.root, outputs, write=True), [])
            self.assertEqual(build_tasks.sync(self.root, outputs), [])

        human = json.loads(outputs[Path("datasets/HumanEval_Cangjie.jsonl")])
        self.assertEqual((human["id"], human["test"]), (2, "tests/2.cj"))
        cls = json.loads(outputs[Path("datasets/ClassEval_Cangjie.jsonl")])
        self.assertEqual(cls["id"], 55)
        self.assertEqual(cls["test"], ["tests/55/3.cj", "tests/55/10.cj"])
        task = self.root / "tasks/classeval-55"
        metadata = (task / "task.toml").read_text()
        self.assertIn("test_group_count = 2", metadata)
        self.assertIn('suite = "ClassEval"\nsource_id = 55\n', metadata)
        human_metadata = (self.root / "tasks/humaneval-2/task.toml").read_text()
        self.assertIn('suite = "HumanEval"\nsource_id = 2\n', human_metadata)
        test = task / "tests/test_00.cj"
        self.assertEqual(test.read_text(), cls["test"][0])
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

    def test_image_default_is_the_newest_selected_sdk(self):
        # Use the real SDK manifest without starting any download workers.
        script = build_tasks.ROOT / "docker/sdk/install.py"
        with patch("concurrent.futures.ThreadPoolExecutor"):
            install = runpy.run_path(str(script))["install"]
            install(self.root, ["all"])
            default = self.root / "default"
            self.assertEqual(default.read_text(), build_tasks.DEFAULT_SDK)
            install(self.root, ["1.0.1", "1.1.5", "1.0.6"])
            self.assertEqual(default.read_text(), "1.1.5")

    def test_versioned_harbor_tasks_are_isolated(self):
        with redirect_stdout(StringIO()):
            original = build_tasks.build(self.root)
            variants = build_tasks.build(self.root, "1.1.5")
            target = self.root / "build/harbor/1.1.5"
            self.assertEqual(build_tasks.sync(target, variants, write=True), [])
            self.assertEqual(build_tasks.sync(target, variants), [])
        self.assertFalse((self.root / build_tasks.TASKS).exists())
        latest = build_tasks.DEFAULT_SDK
        for path, content in variants.items():
            self.assertTrue(path.is_relative_to(build_tasks.TASKS))
            if path.name == "Dockerfile":
                self.assertIn("FROM cangjie-toolchain:local", content)
                self.assertIn("/opt/cangjie/1.1.5/cangjie", content)
                self.assertIn("FROM cjhcoder7/cangjiebench:latest", original[path])
                self.assertIn(f"CANGJIE_VERSION={latest} ", original[path])
                self.assertIn(f"/opt/cangjie/{latest}/cangjie", original[path])
                continue
            self.assertEqual(content, original[path])
            if path.name == "test.sh":
                self.assertIn("/opt/bench/sandbox/verify.py", content)
                self.assertNotIn("cjc ", content)
            elif path.name.startswith("test_"):
                # Import scope and whitespace match the JSONL test, even for ClassEval.
                suite = "ClassEval" if "classeval-" in str(path) else "HumanEval"
                row = json.loads(original[Path(f"datasets/{suite}_Cangjie.jsonl")])
                test = row["test"]
                if isinstance(test, list):
                    test = test[int(path.stem.split("_")[1])]
                self.assertEqual(content, test)

    def test_incomplete_source_is_reported(self):
        folder = self.root / "datasets/humaneval/cangjie"
        (folder / "prompts/3.txt").write_text("unpaired")
        with self.assertRaisesRegex(ValueError, "solutions.*3"):
            list(build_tasks.source_records(folder, "HumanEval"))
