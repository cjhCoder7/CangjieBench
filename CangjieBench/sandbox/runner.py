"""Compile one submission and classify its output independently of Flask."""

from __future__ import annotations

import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

COMPILE_SCRIPT = Path(__file__).resolve().parent.parent / "compile.sh"
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


@dataclass(frozen=True)
class RunResult:
    failure_kind: str
    return_code: int | None = None
    stdout: str | None = None
    stderr: str | None = None

    @property
    def passed(self):
        return self.failure_kind == "passed"


def compile_and_run(code, timeout):
    with tempfile.TemporaryDirectory(prefix="cj_") as workdir:
        (Path(workdir) / "main.cj").write_text(code, encoding="utf-8")
        return subprocess.run(
            ["bash", str(COMPILE_SCRIPT), workdir],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )


def classify(return_code, stdout, stderr):
    """Keep the benchmark's failure precedence for historical comparability."""
    stdout, stderr = stdout.lower(), stderr.lower()
    if "test failed" in stderr or "fail" in stdout:
        return "test_failure"
    if "error" in stderr:
        return "compile_error"
    if return_code != 0:
        if "an exception has occurred" in stderr or "exception:" in stderr:
            return "runtime_exception"
        return "nonzero_exit"
    return "passed"


def run_case(code, timeout):
    try:
        result = compile_and_run(code, timeout)
    except subprocess.TimeoutExpired:
        return RunResult("timeout")

    stdout = ANSI_ESCAPE_RE.sub("", result.stdout)
    stderr = ANSI_ESCAPE_RE.sub("", result.stderr)
    kind = classify(result.returncode, stdout, stderr)
    return RunResult(kind, result.returncode, stdout, None if kind == "passed" else stderr)
