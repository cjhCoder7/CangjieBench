"""Batch-check generated oracle answers inside the Harbor toolchain without starting agents."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

SDK_ROOT = Path("/opt/cangjie")
VERIFIER = Path("/opt/bench/sandbox/verify.py")


def run_task(task):
    version = task.parents[1].name
    name, index = task.name.split("-")
    suite = {"humaneval": "HumanEval", "classeval": "ClassEval"}[name]
    task_id = int(index) if suite == "HumanEval" else index
    tests = task / "tests"
    count = len(list(tests.glob("test_*.cj")))
    pin = SDK_ROOT / version / "stdx-version"
    result = dict(version=version, suite=suite, id=task_id, groups=count, passed=False,
                  stdx=pin.read_text().strip() if pin.exists() else None)
    # Use isolated directories in place of Harbor's per-container mounts.
    with tempfile.TemporaryDirectory() as tmp:
        logs = Path(tmp) / "logs"
        source = Path(tmp) / "main.cj"
        script = (task / "solution/solve.sh").read_text()
        subprocess.run(["bash"], input=script.replace("/workspace/main.cj", str(source), 1),
                       text=True, check=True, cwd=tmp)
        check = subprocess.run(
            [sys.executable, VERIFIER, source, tests, logs],
            env=dict(os.environ, CANGJIE_VERSION=version), cwd=tmp, capture_output=True, text=True,
        )
        if check.returncode:
            result["error"] = check.stderr
            return result
        report = json.loads((logs / "groups.json").read_text())
        groups = report["groups"]
        result["outcomes"] = [g["failure_kind"] for g in groups]
        result["return_codes"] = [g["return_code"] for g in groups]
        result["warnings"] = [g["warnings"] for g in groups]
        result["passed"] = (
            count > 0 and report["version"] == version
            and (logs / "reward.txt").read_text().strip() == "1"
            and result["outcomes"] == ["passed"] * count
            and result["return_codes"] == [0] * count
        )
        if not result["passed"]:
            result["error"] = check.stdout + check.stderr
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="read-only mount of build/harbor")
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    tasks = sorted(args.root.resolve().glob("*/CangjieBench-harbor/*/task.toml"))
    if not tasks or not VERIFIER.is_file():
        parser.error("run inside the toolchain with generated versioned tasks mounted")
    failed = 0
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = [pool.submit(run_task, task.parent) for task in tasks]
        for future in as_completed(futures):
            result = future.result()
            print(json.dumps(result, ensure_ascii=False), flush=True)
            failed += not result["passed"]
    print(f"{len(tasks) - failed}/{len(tasks)} tasks passed", file=sys.stderr)
    return int(failed != 0)


if __name__ == "__main__":
    sys.exit(main())
