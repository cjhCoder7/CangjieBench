# Evaluation guide

[← Home](../README.md) · [中文](./evaluation_zh.md) · [Local file](#evaluate-a-local-file) · [Harbor](#harbor) · [API](#api)

Run the examples from the repository root. [Start the sandbox](./docker.md#start-the-server) for HTTP requests. [Harbor](#harbor) runs independently in Docker.

## Evaluate a local file

This Python 3 example submits the [ClassEval 48 reference solution](../datasets/classeval/cangjie/solutions/48.cj). To grade your own code, point `src` to a `.cj` file containing the imports and implementation. Omit `main` because the sandbox appends the tests.

```bash
suite=classeval
task_id=48
src="datasets/$suite/cangjie/solutions/$task_id.cj"

python3 - "$suite" "$task_id" "$src" <<'PYTHON'
import sys
from pathlib import Path
from pprint import pprint
from tools.evaluate_versions import submit

suite, task_id, source = sys.argv[1:]
body = {
    "id": int(task_id),
    "solution": Path(source).read_text(encoding="utf-8"),
    "timeout": 60,
}
url = "http://127.0.0.1:8080"
result, headers = submit(url, suite, body, request_timeout=900)
print("SDK", headers.get("X-Cangjie-Version", "-"))
print("stdx", headers.get("X-Cangjie-Stdx-Version", "-"))
print("passed", result["passed"])
if result["passed"]:
    print("groups", result["run_result"]["status"])
else:
    pprint(result)
PYTHON
```

With the [default sandbox settings](./docker.md#start-the-server), all four groups should pass. On failure, the example prints the full response.

```text
SDK 1.2.1
stdx 1.2.1.1
passed True
groups [True, True, True, True]
```

For [HumanEval 11](../datasets/humaneval/cangjie/solutions/11.cj), set `suite=humaneval` and `task_id=11` at the top of the example. Expect `groups [True]`.

## Check both datasets with reference answers

Use the server's default SDK to check one reference solution from each JSONL file. Both endpoints should return `True`, with one group for HumanEval 11 and four for ClassEval 48.

<details>
<summary>Run both checks with the batch evaluator</summary>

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

</details>

## Harbor

The [quickstart](../README.md#harbor) runs the checked-in [tasks](../tasks/) directly with SDK `1.2.1`. Each task's [Dockerfile](../tasks/humaneval-11/environment/Dockerfile) selects the SDK independently of the HTTP server.

To use a different SDK, first tag the toolchain image. Skip this step if you [built the images locally](./docker.md#build-from-source).

```bash
docker pull cjhcoder7/cangjiebench:latest
docker tag cjhcoder7/cangjiebench:latest \
  cangjie-toolchain:local
```

Generate a separate task set with Python 3.8 or later. This example runs HumanEval 11 with SDK `1.1.5` using Docker Compose and uv.

```bash
sdk=1.1.5
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 \
  harbor run --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --yes
```

The generator writes to `build/harbor/<SDK>/tasks/` and leaves `tasks/` untouched. Expect an `oracle` reward of **1.0**. In the trial log at `verifier/groups.json`, check `version` for the SDK and `groups` for the individual outcomes.

## API

Send requests to `http://127.0.0.1:8080`. Use `GET /versions` to inspect the server configuration.

Send POST requests with `Content-Type: application/json`. Include `solution` (source code) and `timeout` (seconds) in the body. Each group has its own time limit for compilation and execution combined.

| POST endpoint | Submission |
|:--|:--|
| `/run_code` | Program with `main` |
| `/evaluate_humaneval` | Function and integer `id` |
| `/evaluate_classeval` | Class and integer `id` |

- **Program output** appears in `output` for successful calls to `/run_code`.
- **Evaluation results** use `passed` for the whole task and `run_result.status` for each group. ClassEval's `main_function_passed` describes only the last group.
- **Diagnostics** include `failure_kind` and `message`. Check `run_result.stderr` for compiler errors and `run_result.stdout` for test output. Set `"include_warnings": true` for per-group warnings in `run_result.warnings`.

To [select an SDK for a single request](./docker.md#switch-cangjie-versions), add `sdk_version` to the JSON body. The response headers identify the SDK and, when installed, the stdx version.

## Compare all versions

Start the HTTP sandbox with all 11 SDKs and matching stdx libraries. The batch check runs the Harbor verifier directly inside the toolchain container. Use it only with trusted reference solutions from this repository.

<details>
<summary>Generate tasks and compare both evaluators</summary>

```bash
bash <<'BASH'
set -e
docker pull cjhcoder7/cangjiebench:latest
mkdir -p build/check

sdks=$(python3 -c 'import json, sys; print(*json.load(sys.stdin))' \
  < docker/sdk/versions.json)
for sdk in $sdks; do
  python3 tools/build_tasks.py --write --sdk-version "$sdk"
done

python3 tools/evaluate_versions.py --jobs 8 --warnings \
  > build/check/http.jsonl
docker run --rm \
  -v "$PWD/build/harbor:/tasks:ro" \
  -v "$PWD/tools/evaluate_harbor.py:/check.py:ro" \
  cjhcoder7/cangjiebench:latest \
  python /check.py /tasks --jobs 8 > build/check/harbor.jsonl

python3 tools/compare_evaluations.py \
  build/check/http.jsonl build/check/harbor.jsonl \
  > build/check/summary.csv
BASH
```

</details>

The script compares exit codes, verdicts, stdx versions and compiler warnings. On success, `build/check/summary.csv` reports **248 tasks and 590 matching test groups per SDK**. See the [validation report](../results/sdk_compatibility/alignment_en.md).
