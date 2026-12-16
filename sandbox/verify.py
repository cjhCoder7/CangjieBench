"""Harbor adapter for the same test-group runner as the HTTP sandbox."""

import json
import sys
from pathlib import Path

if __package__:
    from .runner import installed_sdks, run_group
else:  # Invoked as a script by the Harbor verifier.
    from runner import installed_sdks, run_group


def verify(source, tests, logs):
    logs.mkdir(parents=True, exist_ok=True)
    reward = logs / "reward.txt"
    reward.write_text("0\n")
    _, version = installed_sdks()
    if not version or not source.is_file():
        raise ValueError("Missing toolchain or main.cj")
    solution = source.read_text(encoding="utf-8")
    groups = []
    for path in sorted(tests.glob("test_*.cj")):
        result = run_group(solution, path.read_text(encoding="utf-8"), 600, version)
        groups.append({
            "test": path.name,
            "failure_kind": result.failure_kind,
            "return_code": result.return_code,
            "warnings": result.warnings,
        })
        print(path.name, result.failure_kind)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
    (logs / "groups.json").write_text(json.dumps({"version": version, "groups": groups}))
    if groups and all(group["failure_kind"] == "passed" for group in groups):
        reward.write_text("1\n")


if __name__ == "__main__":
    verify(*(Path(arg) for arg in sys.argv[1:]))
