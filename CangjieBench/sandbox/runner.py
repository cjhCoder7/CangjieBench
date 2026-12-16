"""Compile one submission and classify its output independently of Flask."""

from __future__ import annotations

import os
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
    warnings: tuple[str, ...] = ()

    @property
    def passed(self):
        return self.failure_kind == "passed"


def installed_sdks():
    """Read the image configuration once. Legacy images use the bundled stdx SDK."""
    root = os.environ.get("CANGJIE_SDK_ROOT")
    if not root:
        return (), None
    root = Path(root)
    versions = sorted(
        path.name for path in root.iterdir()
        if re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", path.name)
        and (path / "cangjie/envsetup.sh").is_file()
    )
    default = os.environ.get("CANGJIE_VERSION") or (root / "default").read_text().strip()
    if default not in versions:
        raise ValueError(f"Default Cangjie SDK {default!r} is not installed")
    return tuple(versions), default


def compile_and_run(code, timeout, sdk_version=None):
    with tempfile.TemporaryDirectory(prefix="cj_") as workdir:
        (Path(workdir) / "main.cj").write_text(code, encoding="utf-8")
        result = subprocess.run(
            ["bash", str(COMPILE_SCRIPT), workdir, sdk_version or ""],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        log = Path(workdir) / "compiler.log"
        if log.is_file():
            diagnostics = ANSI_ESCAPE_RE.sub("", log.read_text(encoding="utf-8", errors="replace"))
            result.warnings = tuple(re.findall(r"^warning: .*", diagnostics, re.MULTILINE))
            result.compile_failed = result.returncode != 0 and not (Path(workdir) / "main").exists()
        return result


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


def run_case(code, timeout, sdk_version=None):
    try:
        result = compile_and_run(code, timeout, sdk_version)
    except subprocess.TimeoutExpired:
        return RunResult("timeout")

    stdout = ANSI_ESCAPE_RE.sub("", result.stdout)
    stderr = ANSI_ESCAPE_RE.sub("", result.stderr)
    if getattr(result, "compile_failed", False):
        kind = "compile_error"
    elif sdk_version and result.returncode == 0:
        # A warning, or a program printing "no failures", is not a failed assertion.
        kind = "test_failure" if "Test failed!" in stdout else "passed"
    else:
        kind = classify(result.returncode, stdout, stderr)
    return RunResult(
        kind, result.returncode, stdout, None if kind == "passed" else stderr,
        getattr(result, "warnings", ()),
    )


def run_group(solution, test, timeout, sdk_version):
    # A shell heredoc adds a trailing newline, unlike some JSONL solutions.
    return run_case(solution.rstrip("\n") + "\n" + test, timeout, sdk_version)
