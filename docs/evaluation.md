<h1 align="center">CangjieBench · Evaluation guide</h1>

<p align="center"><a href="../README.md">Project home</a> · <a href="./evaluation_zh.md">中文</a> · <a href="./docker.md">Docker</a> · <a href="#check-both-datasets-with-reference-answers">HTTP</a> · <a href="#harbor">Harbor</a> · <a href="#api">API</a> · <a href="#compare-all-versions">Verification</a></p>

Run these examples from the repository root. [Start the sandbox](./docker.md#start-the-server) before submitting code over HTTP. [Harbor](#harbor) runs tasks directly in Docker and works independently of the HTTP server.

## Check both datasets with reference answers

Both datasets use integer IDs. To test your own solution, assign its Cangjie source to `task["solution"]` before calling `evaluate`.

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

The generator requires Python 3.8 or later. The uv command selects Python 3.12 for Harbor 0.28.0.

The toolchain contains no answers or tests. Tag the image locally as `cangjie-toolchain:local` so that the generated Dockerfile can find it.

```bash
docker pull cjhcoder7/cangjiebench:2.1.0
docker tag cjhcoder7/cangjiebench:2.1.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

Expect a reward of **1.0**. Replace the task name with `classeval-48` to check a class. Each group has a 600-second timeout subject to Harbor’s overall task limit. See `verifier/groups.json` in the trial logs for results.

| Task directory | Use | Base image |
|:--|:--|:--|
| [`tasks/`](../tasks/) | 248 checked-in tasks with separate-file compilation | `cjhcoder7/cangjiebench:1.0.0` |
| `build/harbor/<SDK>/tasks/` | Run a selected SDK with the same verifier as HTTP | `cangjie-toolchain:local` |

After upgrading the toolchain image, repeat `docker tag` to update `cangjie-toolchain:local`. To switch SDKs, change `sdk` and run the generator again. Each SDK gets its own directory. The generator leaves the top-level `tasks/` unchanged.

## API

**ID compatibility**　Image `2.1.0` accepts integer IDs for both datasets and continues to accept decimal strings for ClassEval. If you call `2.0.0` directly, send ClassEval IDs as strings such as `"48"`. The [batch client](../tools/evaluate_versions.py) retries older ClassEval lookups automatically and writes integer IDs.

Use the base URL `http://127.0.0.1:8080`. Send POST requests as JSON with `Content-Type: application/json`.

| Request | Submission | Result fields |
|:--|:--|:--|
| `GET /versions` | No body | `default`, `versions`, `stdx` |
| `POST /run_code` | Complete program with `main` | `output` |
| `POST /evaluate_humaneval` | Function with an integer task ID | `passed` |
| `POST /evaluate_classeval` | Class with an integer task ID | `passed` and per-group `run_result.status` |

Every POST request needs `solution` and `timeout`. Evaluation requests also need `id`. Omit `main` when submitting a function or class because the sandbox appends the tests. Compilation and execution share the timeout in seconds, which resets for each group.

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

Keep the HTTP service running and run these commands from the repository root. The batch script invokes the verifier inside the toolchain container. Use it only with trusted reference answers from this repository.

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
