# 评测指南

[← 首页](../README_zh.md) · [English](./evaluation.md) · [本地文件](#评测本地文件) · [Harbor](#harbor) · [API](#接口说明)

以下命令均在仓库根目录执行。评测已有代码时，先[启动 HTTP 沙箱](./docker_zh.md#启动服务)，再提交本地文件或[验证两个数据集的参考解](#用参考答案验证两个数据集)。评测编程智能体时，直接运行 [Harbor 任务](#harbor)即可。

如需复现发布时的验证结果，参见[比对所有版本](#比对所有版本)。

## 评测本地文件

以下示例使用 Python 标准库提交 [ClassEval 第 48 题的参考解](../datasets/classeval/cangjie/solutions/48.cj)。首行的三个参数依次是数据集、整数题号和源文件路径。评测自己的实现时，只需替换文件路径。沙箱会追加测试代码，提交文件应包含必要的导入和类实现，省略 `main`。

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

参考解应通过全部四组测试。第一行显示响应头中的 SDK 和 stdx 版本。

```text
SDK 1.2.1 stdx 1.2.1.1
passed True
groups [True, True, True, True]
```

评测 [HumanEval 11](../datasets/humaneval/cangjie/solutions/11.cj) 时，将第一行的三个参数改成 `humaneval 11 datasets/humaneval/cangjie/solutions/11.cj`。这道题只有一组测试，预期为 `groups [True]`。

## 用参考答案验证两个数据集

下面调用[批量评测脚本](../tools/evaluate_versions.py)中的函数，从两份 JSONL 各取一道题，验证数据加载和两个评测接口。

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

依次输出数据集名、题号、SDK 版本、整题是否通过和测试组数。

```text
HumanEval 11 1.2.1 True 1
ClassEval 48 1.2.1 True 4
```

## Harbor

Harbor 根据任务目录中的 Dockerfile 选择基础镜像。要使用 `2.1.0`，即使 SDK 选用 `1.0.0`，也要先生成该版本的任务。

- **指定 SDK**　`build/harbor/<SDK>/tasks/` 中的任务使用 `cangjie-toolchain:local`，与 HTTP 沙箱共用判分程序。
- **原版镜像**　顶层 [`tasks/`](../tasks/) 中的 248 个任务使用 `cjhcoder7/cangjiebench:1.0.0`，提交代码与测试文件分开编译。

工具链镜像不含参考解和测试。拉取镜像后，先添加生成任务所需的本地标签。任务生成器需要 Python 3.8 或更高版本。下面的 `uv` 命令为 Harbor 0.28.0 选用 Python 3.12。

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

使用 `oracle` 验证参考解时，预期得分为 **1.0**。将任务名换成 `classeval-48` 即可验证类实现题。逐组结果保存在任务日志的 `verifier/groups.json`。

判分程序为每组测试设置 600 秒的上限。Harbor 还对整个验证阶段计时，[HumanEval](../tools/harbor/humaneval/task.toml.in) 为 120 秒，[ClassEval](../tools/harbor/classeval/task.toml.in) 为 600 秒。

升级工具链镜像后，请重新执行 `docker tag`，让 `cangjie-toolchain:local` 指向新镜像。切换 SDK 时，修改 `sdk` 并重新运行生成命令。各版本的任务分别保存，仓库中的 `tasks/` 保持不变。

## 接口说明

服务地址为 `http://127.0.0.1:8080`。POST 请求使用 JSON 格式，并设置 `Content-Type: application/json`。

- `GET /versions` 返回默认 SDK（`default`）、已安装的版本（`versions`）和配套的 `stdx` 版本。
- `POST /run_code` 运行带有 `main` 的完整程序，成功时 `output` 为程序的标准输出。
- `POST /evaluate_humaneval` 评测函数实现，`passed` 表示是否通过全部测试。
- `POST /evaluate_classeval` 评测类实现，`passed` 表示整题结果，`run_result.status` 列出各组结果。

所有 POST 请求都需包含源码 `solution` 和超时时间 `timeout`（秒）。编译和运行共用同一时间上限，按测试组单独计时。两个评测接口还需提供题号 `id`，由沙箱追加测试代码。

可选字段 `sdk_version` 用于[指定本次请求的 SDK](./docker_zh.md#切换仓颉版本)。设置 `"include_warnings": true` 后，`run_result.warnings` 会按组返回编译警告。

**题号兼容性**　`2.1.0` 中两个数据集均使用整数题号，ClassEval 仍兼容数字字符串。向 `2.0.0` 提交 ClassEval 题号时请使用字符串，如 `"48"`。[批量评测脚本](../tools/evaluate_versions.py)在整数题号查找失败时会用字符串重试，输出仍保留整数题号。

**如何判断是否通过**

ClassEval 只有所有组都通过时才返回 `passed: true`。`main_function_passed` 只代表最后一组。下面的响应节选中，第一组失败，整题得分为 0。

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

排查失败时，先查看 `failure_kind`，再按组检查 `run_result.stderr` 和 `run_result.stdout`。如果提示 `missing_dataset_item`，请核对数据集和题号。例如，评测 ClassEval 48 时应向 `/evaluate_classeval` 提交 `"id": 48`。

## 比对所有版本

在仓库根目录运行以下命令，并保持包含全部 11 个 SDK 和 stdx 的 HTTP 沙箱运行。批量检查在工具链容器中直接调用 Harbor 验证器，省去逐题启动 Harbor CLI 的开销。此命令仅用于仓库中可信的参考解。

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

成功时 `build/check/summary.csv` 中每个 SDK 应有 248 道题和 590 组匹配结果。比较器检查退出码、判分、配套库和警告。详见[评测报告](../results/sdk_compatibility/alignment.md)。
