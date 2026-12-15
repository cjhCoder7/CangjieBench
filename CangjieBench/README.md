# Cangjie evaluation sandbox

[CangjieBench](../README.md) · [简体中文](./README_zh.md) · [Start the server](#start-the-server) · [API](#api) · [Maintain tasks](../README.md#maintaining-tasks)

The Docker service accepts Cangjie source over HTTP. It can run a task's tests or execute a standalone program. For agents that work in their own task directories, see the [Harbor quickstart](../README.md#quickstart).

## Prepare the image

Start at the repository root. Run all download and build commands from the sandbox directory.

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

Download the Linux x86-64 SDK and standard extensions before building. The repository excludes both directories.

**1. Cangjie SDK 1.0.0**

Download from the [official website](https://cangjie-lang.cn/en/download/1.0.0) or use the commands below. Ensure the extracted folder is named `cangjie`.

```bash
# Download
wget "https://cangjie-lang.cn/v1/files/auth/downLoad?nsId=142267&fileName=cangjie-sdk-linux-x64-1.0.0.tar.gz&objectKey=68637fc53bcda926055851db" \
  -O cangjie-sdk-linux-x64-1.0.0.tar.gz

# Extract
tar xvf cangjie-sdk-linux-x64-1.0.0.tar.gz
```

**2. Standard extensions (stdx) 1.0.0.1**

Download from [GitCode](https://gitcode.com/Cangjie/cangjie_stdx/releases/v1.0.0.1) or use the commands below.

```bash
# Download
wget https://gitcode.com/Cangjie/cangjie_stdx/releases/download/v1.0.0.1/cangjie-stdx-linux-x64-1.0.0.1.zip

# Extract
unzip cangjie-stdx-linux-x64-1.0.0.1.zip
```

**3. Build and verify the image**

Check that `cangjie/` and `linux_x86_64_llvm/` are next to the [Dockerfile](./Dockerfile).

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

The service runs under Gunicorn. This example maps host port 9000 and sets the worker and thread counts.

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

Send JSON via POST to `http://127.0.0.1:8080`. Every route expects `solution` (the Cangjie source string) and `timeout` (seconds allowed for each compile and run).

| Endpoint | `id` | What runs |
|:--|:--|:--|
| `/evaluate_humaneval` | Integer, e.g. `11` | [HumanEval](./HumanEval_Cangjie.jsonl) function tests |
| `/evaluate_classeval` | String, e.g. `"0"` | [ClassEval](./ClassEval_Cangjie.jsonl) test groups |
| `/run_code` | Omit | A program with its own `main` |

### HumanEval

Submit a function implementation. The sandbox appends the test program and reports the result in `passed`.

<details>
<summary><b>Example Response (passed)</b></summary>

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
<summary><b>Example Response (failed)</b></summary>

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

Submit a class implementation. The sandbox compiles, runs and times each test group independently. The `passed` field covers every group. The `main_function_passed` field reports only the final group.

<details>
<summary><b>Example Response (passed)</b></summary>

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
<summary><b>Example Response (partial failure)</b></summary>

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

The `output` field contains standard output. For failed runs, inspect `failure_kind` and `run_result.stderr`.

<details>
<summary><b>Example Response (passed)</b></summary>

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
<summary><b>Example Response (compile error)</b></summary>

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
