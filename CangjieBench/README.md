# Cangjie evaluation sandbox

[← Home](../README.md) · [中文](./README_zh.md) · [Start](#start-the-server) · [API](#api) · [Maintenance](../README.md#maintaining-tasks)

The sandbox runs in Docker and accepts Cangjie source code over HTTP. It can run the tests for a benchmark task or execute a standalone program. To evaluate an agent in a task directory, follow the [Harbor quickstart](../README.md#quickstart).

## Prepare the image

From the repository root, enter the sandbox directory. Run the download and build commands from this directory.

```bash
cd CangjieBench
```

<details>
<summary>Load an existing cangjie-sandbox.tar archive</summary>

```bash
# Load image
docker load -i cangjie-sandbox.tar

# Verify
docker images | grep cangjie-sandbox
```

Once the image is available, [start the server](#start-the-server).

</details>

### Build from source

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

## Start the server

```bash
docker run -it -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:1.0
```

Send a request from a second terminal. The `output` field should contain `42`.

```bash
curl http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{
    "solution": "main() { println(42) }",
    "timeout": 30
  }'
```

<details>
<summary>Configure ports and concurrency or view logs</summary>

The service uses Gunicorn. This example maps host port 9000 to container port 8080 and sets the number of worker processes and threads per worker.

```bash
docker run -it -p 127.0.0.1:9000:8080 \
  -e GUNICORN_WORKERS=8 \
  -e GUNICORN_THREADS=4 \
  cangjie-sandbox:1.0
```

| Variable | Default | Description |
|:--|:--|:--|
| `GUNICORN_WORKERS` | `4` | Number of Gunicorn worker processes |
| `GUNICORN_THREADS` | `2` | Number of threads per worker |
| `APP_PORT` | `8080` | Port the server listens on |

Use `docker ps` to find the container ID and `docker logs <container_id>` to view logs.

</details>

## API

Send a JSON POST request to the appropriate endpoint at `http://127.0.0.1:8080`. Each request must include `solution` (Cangjie source code) and `timeout` (the combined time limit for compilation and execution, in seconds).

| Endpoint | `id` | What runs |
|:--|:--|:--|
| `/evaluate_humaneval` | Integer, e.g. `11` | [HumanEval](./HumanEval_Cangjie.jsonl) function tests |
| `/evaluate_classeval` | String, e.g. `"0"` | [ClassEval](./ClassEval_Cangjie.jsonl) test groups |
| `/run_code` | Omit | A program with its own `main` |

### HumanEval

Submit a function implementation. The sandbox appends the tests for the given `id` and runs the resulting program. The `passed` field is `true` if all tests pass.

<details>
<summary>Example response for a passing solution</summary>

```json
{
    "passed": true,
    "message": "",
    "failure_kind": "passed",
    "run_result": {
        "status": [true],
        "failure_kind": ["passed"],
        "return_code": [0],
        "stdout": ["All tests passed."],
        "stderr": [null]
    }
}
```
</details>

<details>
<summary>Example response for a failed solution</summary>

```json
{
    "passed": false,
    "message": "error: expected '(', found 'i'",
    "failure_kind": "compile_error",
    "run_result": {
        "status": [false],
        "failure_kind": ["compile_error"],
        "return_code": [1],
        "stdout": [""],
        "stderr": ["error: expected '(', found 'i'"]
    }
}
```
</details>

### ClassEval

Submit a class implementation. The sandbox compiles and runs each test group separately, with a fresh timeout for each group. The `passed` field is `true` only if all groups pass. The `main_function_passed` field reports the outcome of the last group only.

<details>
<summary>Example response when all test groups pass</summary>

```json
{
    "passed": true,
    "message": "",
    "failure_kind": "passed",
    "main_function_passed": true,
    "run_result": {
        "status": [true, true, true],
        "failure_kind": ["passed", "passed", "passed"],
        "return_code": [0, 0, 0],
        "stdout": ["...", "...", "..."],
        "stderr": [null, null, null]
    }
}
```
</details>

<details>
<summary>Example response when some test groups fail</summary>

```json
{
    "passed": false,
    "message": "",
    "failure_kind": "test_failure",
    "main_function_passed": true,
    "run_result": {
        "status": [false, true, true],
        "failure_kind": ["test_failure", "passed", "passed"],
        "return_code": [1, 0, 0],
        "stdout": ["fail", "...", "..."],
        "stderr": [null, null, null]
    }
}
```
</details>

### Standalone programs

Submit a program that defines `main`. On success, `output` contains the program's standard output. On failure, inspect `failure_kind` and `run_result.stderr`.

<details>
<summary>Example response for a successful run</summary>

```json
{
    "message": "",
    "failure_kind": "passed",
    "output": "Hello, Cangjie!",
    "run_result": {
        "status": [true],
        "failure_kind": ["passed"],
        "return_code": [0],
        "stdout": ["Hello, Cangjie!"],
        "stderr": [null]
    }
}
```
</details>

<details>
<summary>Example response for a compilation error</summary>

```json
{
    "message": "error: expected '(', found 'i'",
    "failure_kind": "compile_error",
    "output": null,
    "run_result": {
        "status": [false],
        "failure_kind": ["compile_error"],
        "return_code": [1],
        "stdout": [""],
        "stderr": ["error: expected '(', found 'i'"]
    }
}
```
</details>

## Directory structure

```text
CangjieBench/
├── app.py                      # HTTP routes and Gunicorn entry point
├── sandbox/
│   ├── datasets.py             # Load JSONL and index tests by task ID
│   └── runner.py               # Compile, run and classify a test program
├── ClassEval/                  # Per-task files for ClassEval (Cangjie and Python)
├── HumanEval/                  # Per-task files for HumanEval (Cangjie and Python)
├── ClassEval_Cangjie.jsonl     # Generated ClassEval dataset
├── HumanEval_Cangjie.jsonl     # Generated HumanEval dataset
├── compile.sh                  # Invoke cjc and run the program
├── requirements.txt            # Sandbox Python dependencies
├── Dockerfile                  # Build the sandbox image
├── cangjie/                    # Locally downloaded Cangjie SDK
└── linux_x86_64_llvm/          # Locally downloaded stdx
```
