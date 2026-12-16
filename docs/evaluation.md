# Evaluation guide

[← Home](../README.md) · [中文](./evaluation_zh.md) · [Local file](#evaluate-a-local-file) · [Harbor](#harbor) · [API](#api)

Run the examples from the repository root. To evaluate existing code, [start the HTTP sandbox](./docker.md#start-the-server) and submit a local file or [check both datasets](#check-both-datasets-with-reference-answers). To evaluate a coding agent, [run Harbor](#harbor) directly in Docker.

To reproduce the release checks, [compare HTTP and Harbor across all SDKs](#compare-all-versions).

## Evaluate a local file

This example submits the [reference solution for ClassEval 48](../datasets/classeval/cangjie/solutions/48.cj) using the Python standard library. The three arguments on the first line specify the dataset, integer task ID and source file. To evaluate your own implementation, replace the file path. Include the imports and class definition. Omit `main` because the sandbox appends the tests.

```bash
python3 - classeval 48 datasets/classeval/cangjie/solutions/48.cj <<'PY'
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

suite, task_id, source = sys.argv[1:]
body = {
    "id": int(task_id),
    "solution": Path(source).read_text(encoding="utf-8"),
    "sdk_version": "1.2.1",
    "timeout": 60,
}
request = Request(
    f"http://127.0.0.1:8080/evaluate_{suite}",
    data=json.dumps(body).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urlopen(request) as response:
    result = json.load(response)
    print("SDK", response.headers.get("X-Cangjie-Version"),
          "stdx", response.headers.get("X-Cangjie-Stdx-Version"))
print("passed", result["passed"])
print("groups", result["run_result"]["status"])
if not result["passed"]:
    print(result["failure_kind"], result["message"], result["run_result"]["stderr"])
PY
```

The reference solution should pass all four groups. The first line reports the SDK and stdx versions returned in the response headers.

```text
SDK 1.2.1 stdx 1.2.1.1
passed True
groups [True, True, True, True]
```

For [HumanEval 11](../datasets/humaneval/cangjie/solutions/11.cj), replace the three arguments on the first line with `humaneval 11 datasets/humaneval/cangjie/solutions/11.cj`. This task has one test group, so expect `groups [True]`.

## Check both datasets with reference answers

From the repository root, use the [batch evaluator](../tools/evaluate_versions.py) to load one task from each JSONL file and check both endpoints.

```bash
python3 - <<'PY'
from tools.evaluate_versions import evaluate, tasks

items = {(suite, row["id"]): (row, groups) for suite, row, groups in tasks()}
for suite, task_id in [("HumanEval", 11), ("ClassEval", 48)]:
    task, groups = items[suite, task_id]
    report = evaluate("http://127.0.0.1:8080", "1.2.1", suite, task, groups,
                      timeout=60, warnings=True)
    print(suite, report["id"], report["version"], report["passed"], report["groups"])
PY
```

Each line shows the dataset, integer ID, SDK version, pass status and number of test groups.

```text
HumanEval 11 1.2.1 True 1
ClassEval 48 1.2.1 True 4
```

## Harbor

Harbor selects the base image from the task's Dockerfile. For release `2.1.0`, generate tasks for the chosen SDK, even when selecting SDK `1.0.0`.

- **SDK-specific tasks** in `build/harbor/<SDK>/tasks/` use `cangjie-toolchain:local` and the same grader as the HTTP sandbox.
- **Original tasks** in [`tasks/`](../tasks/) use `cjhcoder7/cangjiebench:1.0.0`. All 248 compile the submission and tests as separate files.

The toolchain image contains no reference solutions or tests. After pulling it, add the local tag used by the generated Dockerfiles. The generator requires Python 3.8 or later. The `uv` command selects Python 3.12 for Harbor 0.28.0.

```bash
docker pull cjhcoder7/cangjiebench:2.1.0
docker tag cjhcoder7/cangjiebench:2.1.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
python3 tools/build_tasks.py --check --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

The `oracle` agent runs the reference solution. Expect a reward of **1.0**. Replace the task name with `classeval-48` to check a class implementation. The trial log at `verifier/groups.json` contains the result for each group.

The grader allows up to 600 seconds per group. Harbor also limits the entire verification step to 120 seconds for [HumanEval](../tools/harbor/humaneval/task.toml.in) and 600 seconds for [ClassEval](../tools/harbor/classeval/task.toml.in).

After upgrading the toolchain image, repeat `docker tag` to update `cangjie-toolchain:local`. To switch SDKs, change `sdk` and run the generator again. Each SDK gets its own directory. The generator leaves the top-level `tasks/` unchanged.

## API

The base URL is `http://127.0.0.1:8080`. Send POST requests as JSON with `Content-Type: application/json`.

- `GET /versions` returns the default SDK (`default`), installed SDKs (`versions`) and matching `stdx` versions.
- `POST /run_code` runs a complete program with `main`. On success, `output` contains standard output.
- `POST /evaluate_humaneval` grades a function. The `passed` field indicates whether all tests passed.
- `POST /evaluate_classeval` grades a class. The `passed` field gives the overall verdict and `run_result.status` lists the group outcomes.

Each POST request requires the source code in `solution` and a `timeout` in seconds. Compilation and execution share this time limit, which resets for each test group. Both evaluation endpoints require a task `id` and append the tests to your code.

Use the optional `sdk_version` field to [select an SDK for one request](./docker.md#switch-cangjie-versions). Set `"include_warnings": true` to receive compiler warnings by group in `run_result.warnings`.

Release `2.1.0` accepts **integer task IDs** for both datasets and still accepts decimal strings for ClassEval. With `2.0.0`, send ClassEval IDs as strings such as `"48"`. The [batch client](../tools/evaluate_versions.py) retries a missing ClassEval ID as a string and keeps the integer ID in its output.

**Reading a verdict**

ClassEval returns `passed: true` only when every group passes. The field `main_function_passed` describes the last group only. In this response excerpt, the first group failed, so the task scores zero.

```json
{
  "passed": false,
  "main_function_passed": true,
  "failure_kind": "test_failure",
  "run_result": {
    "status": [false, true, true],
    "failure_kind": ["test_failure", "passed", "passed"],
    "return_code": [1, 0, 0]
  }
}
```

To investigate failures, check `failure_kind`, then inspect `run_result.stderr` and `run_result.stdout` for the affected group. For `missing_dataset_item`, check the dataset and ID. Send ClassEval 48 to `/evaluate_classeval` with `"id": 48`.

## Compare all versions

Run these commands from the repository root with the HTTP sandbox running and all 11 SDKs and their stdx libraries installed. The batch check invokes the Harbor verifier directly inside the toolchain container, avoiding a separate CLI run per task. Use this command only with trusted reference solutions from this repository.

```bash
docker pull cjhcoder7/cangjiebench:2.1.0
mkdir -p build/check
for sdk in $(python3 -c 'import json; print(*json.load(open("docker/sdk/versions.json")))'); do
  python3 tools/build_tasks.py --write --sdk-version "$sdk" || exit 1
done

python3 tools/evaluate_versions.py --jobs 8 --warnings > build/check/http.jsonl
docker run --rm -v "$PWD/build/harbor:/tasks:ro" \
  -v "$PWD/tools/evaluate_harbor.py:/check.py:ro" cjhcoder7/cangjiebench:2.1.0 \
  python /check.py /tasks --jobs 8 > build/check/harbor.jsonl

python3 tools/compare_evaluations.py build/check/http.jsonl build/check/harbor.jsonl \
  > build/check/summary.csv
```

Expect 248 tasks and 590 matching groups per SDK in `build/check/summary.csv`. The comparison checks exit codes, verdicts, extension versions and warnings. See the [validation results](../results/sdk_compatibility/alignment_en.md).
