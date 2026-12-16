<h1 align="center">CangjieBench · Docker guide</h1>

<p align="center"><a href="../README.md">Project home</a> · <a href="./README_zh.md">中文</a> · <a href="#start-the-server">HTTP</a> · <a href="#switch-cangjie-versions">SDK</a> · <a href="#harbor">Harbor</a> · <a href="#api">API</a> · <a href="#compare-all-versions">Verification</a></p>

| Goal | Docker Hub image | Tools |
|:--|:--|:--|
| [Run Cangjie code](#start-the-server) | [`cjhcoder7/cangjie-sandbox:2.0.0`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Docker, curl |
| [Evaluate a coding agent](#harbor) | [`cjhcoder7/cangjiebench:2.0.0`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Docker Compose, Python 3.8+, uv |

Both images share 11 SDKs, their stdx libraries and the grader. You can run the HTTP example with Docker and curl. Harbor needs a local checkout.

> **Image and SDK versions** · The `latest` tag currently points to image `2.0.0`. The HTTP default is SDK `1.0.0`. The examples below select SDK `1.2.1` explicitly.

<details>
<summary>Pin the 2.0.0 image digests for reproducible runs</summary>

Each Linux x86-64 image is about 3.95 GB compressed and 12.1 GB locally. Docker reuses shared layers. To pin this release, pull by digest and use the same `repository@sha256:digest` reference in `docker run` or `docker tag`.

```bash
docker pull cjhcoder7/cangjiebench@sha256:fa8635521918b735f0e6dfd769383f456a6302209ca6e71c8f6bb17967fa7287
docker pull cjhcoder7/cangjie-sandbox@sha256:f7e8af1b55c7cacf36e12c7f2e8fb5d8c43b0f036de966916a0947aa7a6b7179
```

</details>

## Start the server

Pull the HTTP sandbox and start it in the background. The port binds to localhost. Use a controlled environment because the service executes submitted code.

```bash
docker pull cjhcoder7/cangjie-sandbox:2.0.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.0.0
```

Once the service starts, list the SDKs and check the compiler.

```bash
curl -fsS http://127.0.0.1:8080/versions
curl -i http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{"sdk_version":"1.2.1","solution":"main() { println(42) }","timeout":30}'
```

Expect the headers `X-Cangjie-Version: 1.2.1` and `X-Cangjie-Stdx-Version: 1.2.1.1` and the output `42` followed by a newline. If the first connection fails, check `docker logs cangjie-sandbox`. Stop the server with `docker stop cangjie-sandbox`.

<details>
<summary>Change the default SDK, host port and concurrency</summary>

This example starts a second instance on port 9000. The defaults are 4 Gunicorn workers, 2 threads per worker and port 8080 inside the container.

```bash
docker run --rm -d --name cangjie-sandbox-alt \
  -p 127.0.0.1:9000:8080 -e CANGJIE_VERSION=1.2.1 \
  -e GUNICORN_WORKERS=6 -e GUNICORN_THREADS=4 \
  cjhcoder7/cangjie-sandbox:2.0.0
```

The request field `sdk_version` takes precedence over `CANGJIE_VERSION`. Stop this instance with `docker stop cangjie-sandbox-alt`.

</details>

## Switch Cangjie versions

| SDK series | Available versions | Matching stdx |
|:--|:--|:--|
| 1.0 LTS | `1.0.0`, `1.0.1`, `1.0.3`, `1.0.4`, `1.0.5`, `1.0.6` | `1.0.1` uses `1.0.1.2`. Append `.1` to all others. |
| 1.1 STS | `1.1.0`, `1.1.3`, `1.1.5` | Append `.1` to the SDK version. |
| 1.2 STS | `1.2.0`, `1.2.1` | Append `.1` to the SDK version. |

`GET /versions` returns the default SDK, available versions and stdx mapping. All three POST endpoints accept an optional `sdk_version` string. Unavailable versions return `bad_request`. Set `"include_warnings": true` to receive compiler warnings per group in `run_result.warnings`.

### Check both datasets with reference answers

Run the example from the repository root. HumanEval IDs are integers and ClassEval IDs are strings. To evaluate your own implementation, replace `task["solution"]` with its Cangjie source.

```bash
python3 - <<'PY'
import json
from pathlib import Path
from urllib.request import Request, urlopen

for suite, task_id in [("HumanEval", 11), ("ClassEval", "48")]:
    path = Path("CangjieBench") / f"{suite}_Cangjie.jsonl"
    with path.open(encoding="utf-8") as dataset:
        task = next(row for row in map(json.loads, dataset) if row["id"] == task_id)
    body = dict(id=task_id, solution=task["solution"], timeout=60,
                sdk_version="1.2.1", include_warnings=True)
    request = Request(
        f"http://127.0.0.1:8080/evaluate_{suite.lower()}",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request) as response:
        result = json.load(response)
        print(suite, task_id, response.headers["X-Cangjie-Version"],
              result["passed"], result["run_result"]["status"])
PY
```

**Expected output**

```text
HumanEval 11 1.2.1 True [True]
ClassEval 48 1.2.1 True [True, True, True, True]
```

## Harbor

Run the following commands from the repository root. The generator requires Python 3.8 or later. The uv command selects Python 3.12 for Harbor 0.28.0.

The toolchain contains no answers or tests. Tag the image locally as `cangjie-toolchain:local` so that the generated Dockerfile can find it.

```bash
docker pull cjhcoder7/cangjiebench:2.0.0
docker tag cjhcoder7/cangjiebench:2.0.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/CangjieBench-harbor/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

Expect a reward of **1.0**. Replace the task name with `classeval-48` to check a class. To switch versions, repeat the commands starting at `sdk=...`. Each group has a 600-second timeout subject to Harbor’s overall task limit. See `verifier/groups.json` in the trial logs for results.

> **Task directories** · Versioned tasks live in `build/harbor/<version>/CangjieBench-harbor/`. The checked-in `CangjieBench-harbor/` directory continues to use `cjhcoder7/cangjiebench:1.0.0` and separate-file compilation.

## API

Use the base URL `http://127.0.0.1:8080`. Send POST requests as JSON with `Content-Type: application/json`.

| Request | Submission | Result fields |
|:--|:--|:--|
| `GET /versions` | No body | `default`, `versions`, `stdx` |
| `POST /run_code` | Complete program with `main` | `output` |
| `POST /evaluate_humaneval` | Function with an integer task ID | `passed` |
| `POST /evaluate_classeval` | Class with a string task ID | `passed` and per-group `run_result.status` |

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

To investigate failures, check `failure_kind`, then inspect `run_result.stderr` and `run_result.stdout` for the affected group. For `missing_dataset_item`, check the ID and its type. ClassEval expects a string such as `"48"`.

## Compare all versions

Keep the HTTP service running and run these commands from the repository root. The batch script invokes the verifier inside the toolchain container. Use it only with trusted reference answers from this repository.

```bash
docker pull cjhcoder7/cangjiebench:2.0.0
mkdir -p build/check
for sdk in $(python3 -c 'import json; print(*json.load(open("CangjieBench/docker/sdks.json")))'); do
  python3 tools/build_tasks.py --write --sdk-version "$sdk" || exit 1
done

python3 tools/evaluate_versions.py --jobs 8 --warnings > build/check/http.jsonl
docker run --rm -v "$PWD/build/harbor:/tasks:ro" \
  -v "$PWD/tools/evaluate_harbor.py:/check.py:ro" cjhcoder7/cangjiebench:2.0.0 \
  python /check.py /tasks --jobs 8 > build/check/harbor.jsonl

python3 tools/compare_evaluations.py build/check/http.jsonl build/check/harbor.jsonl \
  > build/check/summary.csv
```

Expect 248 tasks and 590 matching groups per SDK in `build/check/summary.csv`. The comparison checks exit codes, verdicts, extension versions and warnings. See the [validation results](../Results/sdk_compatibility/alignment_en.md).

## Build from source

Run `bash tools/build_images.sh` from the repository root. It builds `cangjie-toolchain:aligned` and `cangjie-sandbox:aligned` and updates the local Harbor alias. Repeat the Docker Hub `docker tag` command to switch back to the release.

The [Dockerfile](./Dockerfile.multi) uses the [SDK manifest](./docker/sdks.json) and [stdx hashes](./stdx/sha256.json). The script passes `SDK_VERSIONS=all` and `WITH_STDX=1`. Direct builds default to SDKs 1.0.0 and 1.2.1. Use `--build-arg SDK_VERSIONS="1.0.0 1.2.1"` for a subset or `--build-arg WITH_STDX=0` for the standard library alone. Buildx is recommended.

<details>
<summary>Legacy sandbox 1.0 · Build manually or load an archive</summary>

This optional workflow reproduces the original environment with SDK 1.0.0 and static stdx 1.0.0.1. Start at the repository root.

```bash
cd CangjieBench
```

**Option A · Load an archive**

```bash
# Load image
docker load -i cangjie-sandbox.tar

# Verify
docker images | grep cangjie-sandbox
```

Check that the loaded image has the tag `cangjie-sandbox:1.0`.

**Option B · Build from source**

Building the image requires the Cangjie SDK and standard extensions for Linux x86-64. Download both packages separately.

**1. Cangjie SDK 1.0.0**

Download the SDK from the [official website](https://cangjie-lang.cn/en/download/1.0.0) or run the commands below. The extracted directory must be named `cangjie`.

```bash
# Download
wget "https://cangjie-lang.cn/v1/files/auth/downLoad?nsId=142267&fileName=cangjie-sdk-linux-x64-1.0.0.tar.gz&objectKey=68637fc53bcda926055851db" \
  -O cangjie-sdk-linux-x64-1.0.0.tar.gz

# Extract
tar xvf cangjie-sdk-linux-x64-1.0.0.tar.gz
```

**2. Standard extensions (stdx) 1.0.0.1**

Download the standard extensions from [GitCode](https://gitcode.com/Cangjie/cangjie_stdx/releases/v1.0.0.1) or run the commands below.

```bash
# Download
wget https://gitcode.com/Cangjie/cangjie_stdx/releases/download/v1.0.0.1/cangjie-stdx-linux-x64-1.0.0.1.zip

# Extract
unzip cangjie-stdx-linux-x64-1.0.0.1.zip
```

**3. Build and verify the image**

Verify that `cangjie/` and `linux_x86_64_llvm/` are in the same directory as the [Dockerfile](./Dockerfile).

```bash
# Build
docker build -t cangjie-sandbox:1.0 .

# Verify
docker image ls
# REPOSITORY          TAG
# cangjie-sandbox     1.0
```

After either option, start the legacy service.

```bash
docker run --rm -p 127.0.0.1:8080:8080 cangjie-sandbox:1.0
```

</details>
