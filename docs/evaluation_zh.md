# 评测指南

[← 首页](../README_zh.md) · [English](./evaluation.md) · [本地文件](#评测本地文件) · [Harbor](#harbor) · [API](#接口说明)

在仓库根目录运行以下命令。HTTP 评测需要先[启动沙箱](./docker_zh.md#启动服务)。[Harbor](#harbor) 可在 Docker 中独立运行。

## 评测本地文件

以下示例用 Python 3 提交 [ClassEval 第 48 题的参考解](../datasets/classeval/cangjie/solutions/48.cj)。评测自己的实现时，将 `src` 改为本地 `.cj` 文件的路径。文件中保留必要的导入和实现即可，沙箱会追加测试代码，无需另写 `main`。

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

使用[默认沙箱配置](./docker_zh.md#启动服务)时，参考解应通过全部四组测试。若评测失败，示例会打印完整的响应内容。

```text
SDK 1.2.1
stdx 1.2.1.1
passed True
groups [True, True, True, True]
```

评测 [HumanEval 第 11 题](../datasets/humaneval/cangjie/solutions/11.cj)时，将示例开头的两行改为 `suite=humaneval` 和 `task_id=11`。该题只有一组测试，预期输出为 `groups [True]`。

## 用参考答案验证两个数据集

从两份 JSONL 文件中各取一道题，使用服务默认的 SDK 验证两个评测接口。两题均应返回 `True`，其中 HumanEval 第 11 题有一组测试，ClassEval 第 48 题有四组。

<details>
<summary>使用批量评测脚本验证两道题</summary>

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

[快速开始](../README_zh.md#harbor)使用仓库自带的[任务](../tasks/)，默认 SDK 为 `1.2.1`。每个任务的 [Dockerfile](../tasks/humaneval-11/environment/Dockerfile) 都指定了 SDK 版本，不受 HTTP 服务设置的影响。

如需切换 SDK，先为工具链镜像添加本地标签。已[从源码构建镜像](./docker_zh.md#从源码构建)时，可跳过这一步。

```bash
docker pull cjhcoder7/cangjiebench:latest
docker tag cjhcoder7/cangjiebench:latest \
  cangjie-toolchain:local
```

使用 Python 3.8 或更高版本生成独立的任务目录。以下示例用 Docker Compose 和 uv 在 SDK `1.1.5` 下运行 HumanEval 第 11 题。

```bash
sdk=1.1.5
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 \
  harbor run --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --yes
```

生成的任务保存在 `build/harbor/<SDK>/tasks/`，不会覆盖顶层 `tasks/`。使用 `oracle` 验证参考解时，预期得分为 **1.0**。任务日志 `verifier/groups.json` 中的 `version` 记录实际使用的 SDK 版本，`groups` 列出各组测试结果。

## 接口说明

服务地址为 `http://127.0.0.1:8080`。使用 `GET /versions` 查看服务配置。

POST 请求需设置 `Content-Type: application/json`，正文中必须包含 `solution`（源码）和 `timeout`（秒）。每组测试单独计时，编译和运行共用该组的时间上限。

| POST 接口 | 提交内容 |
|:--|:--|
| `/run_code` | 含 `main` 的完整程序 |
| `/evaluate_humaneval` | 函数实现和整数题号 `id` |
| `/evaluate_classeval` | 类实现和整数题号 `id` |

- **程序输出**　`/run_code` 执行成功时，`output` 返回程序的标准输出。
- **评测结果**　`passed` 表示整题是否通过，`run_result.status` 列出各组结果。ClassEval 的 `main_function_passed` 仅表示最后一组是否通过。
- **诊断信息**　失败时先看 `failure_kind` 和 `message`，再从 `run_result.stderr` 查看编译错误，从 `run_result.stdout` 查看测试输出。设置 `"include_warnings": true` 后，`run_result.warnings` 会列出各组编译警告。

如需[为单次请求指定 SDK](./docker_zh.md#切换仓颉版本)，请在 JSON 正文中加入 `sdk_version`。响应头会给出实际使用的 SDK 版本。若已安装 stdx，还会返回其版本号。

## 比对所有版本

启动包含全部 11 个 SDK 和配套 stdx 的 HTTP 沙箱。批量比对脚本在工具链容器中直接调用 Harbor 验证器，仅适用于仓库中可信的参考解。

<details>
<summary>生成各版本的任务并比对两种评测结果</summary>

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

脚本逐组核对退出码、判分结果、stdx 版本和编译警告。比对成功后，`build/check/summary.csv` 中每个 SDK 应有 **248 道题、590 组匹配结果**。详见[验证报告](../results/sdk_compatibility/alignment.md)。
