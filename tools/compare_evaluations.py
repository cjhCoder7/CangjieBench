"""Compare the full HTTP and Harbor reference runs and emit a per-SDK CSV."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

if __package__:
    from .evaluate_versions import ROOT, tasks
else:
    from evaluate_versions import ROOT, tasks


def read_results(path):
    results = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            # Older ClassEval logs used decimal strings. Canonicalize before duplicate checks.
            value = row["id"]
            if (
                row["suite"] == "ClassEval" and isinstance(value, str)
                and value.isascii() and value.isdecimal()
            ):
                row["id"] = int(value)
            if type(row["id"]) is not int or row["id"] < 0:
                raise ValueError(f"invalid task ID in {path}: {value!r}")
            key = (row["version"], row["suite"], row["id"])
            if key in results:
                raise ValueError(f"duplicate result in {path}: {key}")
            results[key] = row
    return results


def check_pair(left, right, count, stdx):
    for row in (left, right):
        if row.get("stdx") != stdx:
            raise ValueError("incorrect stdx version")
        if row["groups"] != count or len(row.get("warnings", [])) != count:
            raise ValueError("incomplete groups or warnings")
        if row["outcomes"] != ["passed"] * count or row["return_codes"] != [0] * count:
            raise ValueError(f"group failure: {row['outcomes']}")
        if row["passed"] is not True:
            raise ValueError("task failed")
    if left["warnings"] != right["warnings"]:
        raise ValueError("different compiler warnings")


def summarize(http, harbor):
    versions = json.loads((ROOT / "docker/sdk/versions.json").read_text())
    pins = json.loads((ROOT / "docker/stdx/versions.json").read_text())
    pairs = {pin.rsplit(".", 1)[0]: pin for pin in pins}
    cases = {(suite, row["id"]): count for suite, row, count in tasks()}
    expected = {(v, s, i) for v in versions for s, i in cases}
    for name, results in (("HTTP", http), ("Harbor", harbor)):
        if expected != results.keys():
            diff = expected.symmetric_difference(results)
            raise ValueError(f"{name} has {len(diff)} missing or extra tasks, including {next(iter(diff))}")

    summary = []
    for version in versions:
        warnings = Counter()
        warned = 0
        for (suite, task_id), count in cases.items():
            key = version, suite, task_id
            try:
                check_pair(http[key], harbor[key], count, pairs[version])
            except ValueError as error:
                raise ValueError(f"{key}: {error}") from error
            for group in http[key]["warnings"]:
                warned += bool(group)
                for message in group:
                    kind = next(
                        (k for k in ("unused function", "unused import", "unused variable",
                                     "unreachable block", "deprecated") if k in message),
                        "other",
                    )
                    warnings[kind] += 1
        summary.append({
            "sdk": version, "stdx": pairs[version], "tasks_per_path": len(cases),
            "matched_groups": sum(cases.values()), "groups_with_warnings": warned,
            "unused_function": warnings["unused function"], "unused_import": warnings["unused import"],
            "unused_variable": warnings["unused variable"], "unreachable": warnings["unreachable block"],
            "deprecated": warnings["deprecated"], "other": warnings["other"],
        })
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("http", type=Path)
    parser.add_argument("harbor", type=Path)
    args = parser.parse_args()
    try:
        rows = summarize(read_results(args.http), read_results(args.harbor))
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
