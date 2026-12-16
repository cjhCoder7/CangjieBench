"""Regression checks for ClassEval reference answers, outside benchmark scoring."""

import os
import random
import re
import runpy
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "CangjieBench/ClassEval"
CJ = ROOT / "Cangjie"


class ClassEvalStabilityTests(unittest.TestCase):
    def test_shuffle_in_starter_matches_solution(self):
        def shuffle(folder):
            code = (CJ / folder / "12.cj").read_text(encoding="utf-8")
            start = code.index("public static func shuffle_arraylist")
            end = code.index("public static func create_deck", start)
            return re.sub(r"/\*.*?\*/|//[^\n]*", "", code[start:end], flags=re.S).split()

        self.assertEqual(shuffle("Prompts"), shuffle("Solutions"))

    def test_hostname_task_does_not_require_deprecated_imports(self):
        for path in [CJ / "Prompts/48.cj", CJ / "Solutions/48.cj", *(CJ / "Tests/48").glob("*.cj")]:
            self.assertNotIn("gethostname", path.read_text(), path)

    @unittest.skipUnless(shutil.which("cjc") and Path("/proc/sys/kernel/hostname").exists(),
                         "requires a Linux Cangjie SDK")
    def test_hostname_matches_kernel_even_with_a_stale_environment(self):
        solution = (CJ / "Solutions/48.cj").read_text()
        tests = (CJ / "Tests/48/2.cj").read_text()
        program = solution + '\nmain() { println(IpUtil.get_hostname("0.0.0.0") ?? "") }'
        with tempfile.TemporaryDirectory() as tmp:
            for source in (solution + "\n" + tests, program):
                Path(tmp, "main.cj").write_text(source)
                result = subprocess.run(
                    ["cjc", "-j", "1", "main.cj", "-o", "main"],
                    cwd=tmp, capture_output=True, text=True, timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("deprecated", result.stderr.lower())
            output = subprocess.check_output(
                ["./main"], cwd=tmp, env=dict(os.environ, HOSTNAME="stale.invalid"),
                text=True, timeout=30,
            )
            self.assertEqual(output, socket.gethostname() + "\n")

    def test_python_board_counts_and_neighbors(self):
        game = runpy.run_path(str(ROOT / "Python/Solutions/58.py"))["MinesweeperGame"]
        game.generate_mine_sweeper_map.__globals__["random"] = random.Random(42)
        for n in (1, 2, 3, 5):
            for k in range(n * n + 4):
                grid = game(n, k).minesweeper_map
                marked = {(i, j) for i, row in enumerate(grid)
                          for j, value in enumerate(row) if value == "X"}
                self.assertEqual(len(marked), min(k, n * n))
                for i, row in enumerate(grid):
                    for j, value in enumerate(row):
                        if (i, j) not in marked:
                            expected = sum(abs(i - x) <= 1 and abs(j - y) <= 1 for x, y in marked)
                            self.assertEqual(value, expected)

    @unittest.skipUnless(shutil.which("cjc"), "requires an active Cangjie SDK")
    def test_upper_bound_and_repeated_draws(self):
        # Always choose the uppermost legal index. This would overrun the old
        # shuffle and repeatedly select the same square in the old board code.
        stub = """
class Random {
    public func nextInt64(upper: Int64): Int64 {
        if (upper <= 0) { throw Exception("empty range") }
        return upper - 1
    }
}
"""
        for task, group in [(12, 0), (58, 0), (58, 1), (58, 4)]:
            with self.subTest(task=task, group=group), tempfile.TemporaryDirectory() as tmp:
                solution = (CJ / f"Solutions/{task}.cj").read_text(encoding="utf-8")
                tests = (CJ / f"Tests/{task}/{group}.cj").read_text(encoding="utf-8")
                self.assertIn("import std.random.Random", solution)
                source = solution.replace("import std.random.Random", "") + stub + tests
                Path(tmp, "main.cj").write_text(source, encoding="utf-8")
                for command in (["cjc", "-j", "1", "main.cj", "-o", "main"], ["./main"]):
                    result = subprocess.run(command, cwd=tmp, capture_output=True, text=True, timeout=60)
                    self.assertEqual(result.returncode, 0, result.stderr)
