# Evaluation guide

[← Home](../README.md) · [中文](./evaluation_zh.md) · [Local file](#evaluate-a-local-file) · [Harbor](#harbor) · [API](#api)

Run these commands from the repository root. [Start the HTTP sandbox](./docker.md#start-the-server) before submitting code. [Harbor](#harbor) runs independently.

## Evaluate a local file

The first line gives the dataset, integer task ID and source path for [ClassEval 48](../datasets/classeval/cangjie/solutions/48.cj). Replace the path to grade your own implementation. Include the required imports and omit `main` because the sandbox appends the tests.

```bash
python3 - classeval 48 datasets/classeval/cangjie/solutions/48.cj <<'PYTHON'
import sys
from pathlib import Path
from tools.evaluate_versions import submit

suite, task_id, source = sys.argv[1:]
body = {"id": int(task_id), "solution": Path(source).read_text(encoding="utf-8"), "timeout": 60}
result, headers = submit("http://127.0.0.1:8080", suite, body, request_timeout=900)
print("SDK", headers["X-Cangjie-Version"], "stdx", headers["X-Cangjie-Stdx-Version"])
print("passed", result["passed"], "groups", result["run_result"]["status"])
if not result["passed"]:
    print(result["failure_kind"], result["message"], result["run_result"]["stderr"])
PYTHON
```

Expect `passed True groups [True, True, True, True]`. For [HumanEval 11](../datasets/humaneval/cangjie/solutions/11.cj), use `humaneval 11 datasets/humaneval/cangjie/solutions/11.cj` on the first line.

## Check both datasets with reference answers

Read one task from each JSONL file and check both endpoints with the server's default SDK.

```bash
python3 - <<'PYTHON'
import json
from urllib.request import urlopen
from tools.evaluate_versions import evaluate, tasks

url = "http://127.0.0.1:8080"
with urlopen(url + "/versions") as response:
    sdk = json.load(response)["default"]
for suite, row, groups in tasks():
    if (suite, row["id"]) in {("HumanEval", 11), ("ClassEval", 48)}:
        report = evaluate(url, sdk, suite, row, groups, timeout=60)
        print(suite, row["id"], report["passed"], groups)
PYTHON
```

Both tasks should return `True`. HumanEval 11 has one test group and ClassEval 48 has four.

## Harbor

The [quickstart](../README.md#harbor) runs the checked-in [`tasks/`](../tasks/) directly. To use another SDK, generate tasks for that version with Python 3.8 or later.

```bash
docker pull cjhcoder7/cangjiebench:latest
docker tag cjhcoder7/cangjiebench:latest cangjie-toolchain:local

sdk=1.1.5
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" --agent oracle --env docker --yes
```

The generator writes to `build/harbor/<SDK>/tasks/` and leaves `tasks/` untouched. The `oracle` agent should score **1.0**. See `verifier/groups.json` in the trial logs for individual results.

## API

The base URL is `http://127.0.0.1:8080`. Send POST requests as `application/json` with the source code in `solution` and a `timeout` in seconds for compilation and execution combined per group.

| Endpoint | Input and result |
|:--|:--|
| `GET /versions` | Lists the default SDK, installed versions and matching stdx releases |
| `POST /run_code` | Accepts a program with `main` and returns standard output in `output` |
| `POST /evaluate_humaneval` | Accepts an integer `id` and a function implementation |
| `POST /evaluate_classeval` | Accepts an integer `id` and a class implementation |

Both evaluation endpoints return **`passed`** for the entire task and `run_result.status` for individual groups. In ClassEval, `main_function_passed` covers only the last group. Check `failure_kind` and `run_result.stderr` for failures.

Use `sdk_version` to [switch SDKs](./docker.md#switch-cangjie-versions) or set `"include_warnings": true` to see compiler warnings in `run_result.warnings`.

## Compare all versions

Start the HTTP sandbox with all SDKs and stdx libraries installed. The batch script invokes the Harbor verifier directly in the toolchain container. Use it only with trusted reference solutions from this repository.

```bash
docker pull cjhcoder7/cangjiebench:latest
mkdir -p build/check
for sdk in $(python3 -c 'import json; print(*json.load(open("docker/sdk/versions.json")))'); do
  python3 tools/build_tasks.py --write --sdk-version "$sdk" || exit 1
done

python3 tools/evaluate_versions.py --jobs 8 --warnings > build/check/http.jsonl
docker run --rm -v "$PWD/build/harbor:/tasks:ro" \
  -v "$PWD/tools/evaluate_harbor.py:/check.py:ro" cjhcoder7/cangjiebench:latest \
  python /check.py /tasks --jobs 8 > build/check/harbor.jsonl

python3 tools/compare_evaluations.py build/check/http.jsonl build/check/harbor.jsonl \
  > build/check/summary.csv
```

Expect 248 tasks and 590 matching groups per SDK in `build/check/summary.csv`. The comparison checks exit codes, verdicts, extension versions and warnings. See the [validation results](../results/sdk_compatibility/alignment_en.md).
