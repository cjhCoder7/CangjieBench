"""Run the reference answers on every installed SDK. Write one JSON line per task."""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets"


def tasks():
    for suite in ("ClassEval", "HumanEval"):
        with (DATA / f"{suite}_Cangjie.jsonl").open(encoding="utf-8") as dataset:
            for line in dataset:
                row = json.loads(line)
                groups = len(row["test"]) if isinstance(row["test"], list) else 1
                yield suite, row, groups


def submit(url, suite, payload, request_timeout):
    request = Request(
        f"{url}/evaluate_{suite.lower()}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=request_timeout) as response:
        result = json.load(response)
        if not isinstance(result, dict):
            raise ValueError("expected a JSON object from the sandbox")
        return result, response.headers


def evaluate(url, version, suite, row, groups, timeout, warnings=False):
    payload = dict(id=row["id"], solution=row["solution"], sdk_version=version, timeout=timeout)
    if warnings:
        payload["include_warnings"] = True
    record = dict(version=version, suite=suite, id=row["id"], groups=groups, passed=False)
    try:
        request_timeout = groups * timeout + 60
        result, headers = submit(url, suite, payload, request_timeout)
        # The 2.0.0 sandbox only recognized ClassEval strings. Retry only a failed
        # lookup, before any compilation, and keep the integer ID in the result.
        if suite == "ClassEval" and result.get("failure_kind") == "missing_dataset_item":
            legacy = dict(payload, id=str(row["id"]))
            result, headers = submit(url, suite, legacy, request_timeout)
        selected = headers.get("X-Cangjie-Version")
        record["stdx"] = headers.get("X-Cangjie-Stdx-Version")
        if selected != version:
            raise ValueError(f"expected SDK {version}, received {selected!r}")
        run = result["run_result"]
        if any(len(run[k]) != groups for k in ("status", "failure_kind", "return_code")):
            raise ValueError("unexpected number of test groups")
        record["outcomes"] = run["failure_kind"]
        record["return_codes"] = run["return_code"]
        if warnings:
            record["warnings"] = run["warnings"]
            if len(record["warnings"]) != groups:
                raise ValueError("unexpected number of warning lists")
        record["passed"] = (
            result["passed"] is True and run["status"] == [True] * groups
            and run["return_code"] == [0] * groups and run["failure_kind"] == ["passed"] * groups
        )
        if not record["passed"]:
            record["details"] = result
    except (OSError, ValueError, TypeError, KeyError) as exc:
        record["error"] = str(exc)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--timeout", type=int, default=600, help="seconds per test group")
    parser.add_argument("--warnings", action="store_true", help="record compiler warnings per group")
    args = parser.parse_args()
    url = args.url.rstrip("/")
    with urlopen(f"{url}/versions", timeout=15) as response:
        versions = json.load(response)["versions"]
    if not versions or args.jobs < 1 or args.timeout < 1:
        parser.error("require a multi-SDK sandbox, positive job count and positive timeout")

    cases = list(tasks())
    passed = dict.fromkeys(versions, 0)
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = [
            pool.submit(evaluate, url, version, suite, row, groups, args.timeout, args.warnings)
            for suite, row, groups in cases for version in versions
        ]
        for future in as_completed(futures):
            record = future.result()
            print(json.dumps(record, ensure_ascii=False), flush=True)
            passed[record["version"]] += record["passed"]
    for version, count in passed.items():
        print(f"{version}  {count}/{len(cases)} tasks passed", file=sys.stderr)
    return int(any(count != len(cases) for count in passed.values()))


if __name__ == "__main__":
    sys.exit(main())
