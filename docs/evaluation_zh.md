# 评测指南

[← 首页](../README_zh.md) · [English](./evaluation.md) · [本地文件](#评测本地文件) · [Harbor](#harbor) · [API](#接口说明)

在仓库根目录执行以下命令。提交代码前先[启动 HTTP 沙箱](./docker_zh.md#启动服务)。[Harbor](#harbor) 可独立运行。

## 评测本地文件

首行依次指定数据集、整数题号和源码路径。以下示例评测 [ClassEval 48](../datasets/classeval/cangjie/solutions/48.cj)。评测自己的实现时，替换文件路径即可。保留必要的导入，省略 `main`，沙箱会追加测试。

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

参考解应返回 `passed True groups [True, True, True, True]`。评测 [HumanEval 11](../datasets/humaneval/cangjie/solutions/11.cj) 时，改用 `humaneval 11 datasets/humaneval/cangjie/solutions/11.cj`。

## 用参考答案验证两个数据集

从两份 JSONL 各取一道题，使用服务默认的 SDK 验证两个评测接口。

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

两题应均返回 `True`。HumanEval 11 有一组测试，ClassEval 48 有四组。

## Harbor

[快速开始](../README_zh.md#harbor)可直接运行 [`tasks/`](../tasks/) 下的任务。使用其他 SDK 时，先用 Python 3.8+ 生成对应版本的任务。

```bash
docker pull cjhcoder7/cangjiebench:latest
docker tag cjhcoder7/cangjiebench:latest cangjie-toolchain:local

sdk=1.1.5
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" --agent oracle --env docker --yes
```

生成结果保存在 `build/harbor/<SDK>/tasks/`，不会覆盖 `tasks/`。用 `oracle` 验证参考解时，预期得分为 **1.0**。逐组结果见任务日志 `verifier/groups.json`。

## 接口说明

服务地址为 `http://127.0.0.1:8080`。POST 请求使用 `application/json`，必填字段为源码 `solution` 和每组编译、运行共用的时限 `timeout`（秒）。

| 接口 | 输入与结果 |
|:--|:--|
| `GET /versions` | 返回默认 SDK、已安装版本和配套的 stdx |
| `POST /run_code` | 提交含 `main` 的程序，从 `output` 读取标准输出 |
| `POST /evaluate_humaneval` | 提交整数题号 `id` 和函数实现 |
| `POST /evaluate_classeval` | 提交整数题号 `id` 和类实现 |

两个评测接口都以 **`passed`** 表示整题是否通过，`run_result.status` 给出各组结果。ClassEval 的 `main_function_passed` 仅表示最后一组。失败时查看 `failure_kind` 和 `run_result.stderr`。

可用 `sdk_version` [切换 SDK](./docker_zh.md#切换仓颉版本)，用 `"include_warnings": true` 在 `run_result.warnings` 中查看编译警告。

## 比对所有版本

启动包含全部 SDK 和 stdx 的 HTTP 沙箱后，执行以下命令。批量脚本在工具链容器内直接调用 Harbor 验证器，仅用于仓库中的可信参考解。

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

成功时 `build/check/summary.csv` 中每个 SDK 应有 248 道题和 590 组匹配结果。比较器检查退出码、判分、配套库和警告。详见[评测报告](../results/sdk_compatibility/alignment.md)。
