<h1 align="center">CangjieBench · 评测指南</h1>

<p align="center"><a href="../README_zh.md">项目首页</a> · <a href="./evaluation.md">English</a> · <a href="./docker_zh.md">Docker</a> · <a href="#评测本地文件">本地文件</a> · <a href="#用参考答案验证两个数据集">参考答案</a> · <a href="#harbor">Harbor</a> · <a href="#接口说明">API</a> · <a href="#比对所有版本">全量验证</a></p>

在仓库根目录执行下方命令。通过 HTTP 提交代码前，请先[启动沙箱](./docker_zh.md#启动服务)。用 [Harbor](#harbor) 评测智能体时，直接运行任务即可，无需启动 HTTP 服务。

## 评测本地文件

下面用 Python 标准库提交 [ClassEval 48 的参考解](../datasets/classeval/cangjie/solutions/48.cj)。第一行的三个参数依次是数据集、整数题号和源文件路径。评测自己的实现时，替换文件路径即可。沙箱会追加测试，`.cj` 文件只需包含导入语句和题目要求的实现。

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

要用镜像 `2.1.0` 评测，请先生成指定 SDK 的任务。即便选择 SDK `1.0.0`，也应运行 `build/harbor/1.0.0/tasks/` 下的任务。

| 任务目录 | 用途 | 基础镜像 |
|:--|:--|:--|
| [`tasks/`](../tasks/) | 仓库自带的 248 道题，沿用分文件编译 | `cjhcoder7/cangjiebench:1.0.0` |
| `build/harbor/<SDK>/tasks/` | 用指定 SDK 运行，与 HTTP 共用判分程序 | `cangjie-toolchain:local` |

生成器使用 Python 3.8 或更高版本。uv 会为 Harbor 0.28.0 选用 Python 3.12。

工具链镜像不含参考答案和测试。生成的 Dockerfile 使用 `cangjie-toolchain:local`，因此拉取后需要为镜像添加这个本地标签。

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

预期得分为 **1.0**。将任务名换成 `classeval-48` 可验证类实现。每组测试限时 600 秒，任务总时限以各题的 `task.toml` 为准。逐组结果位于任务日志的 `verifier/groups.json`。

升级工具链镜像后，请重新执行 `docker tag`，让 `cangjie-toolchain:local` 指向新镜像。切换 SDK 时，修改 `sdk` 并重新运行生成命令。各版本的任务分别保存，仓库中的 `tasks/` 保持不变。

## 接口说明

**题号兼容性**　`2.1.0` 的两个接口均接受整数题号，ClassEval 也接受旧客户端发送的数字字符串。若仍使用 `2.0.0`，请把 ClassEval 题号写成 `"48"`。[批量评测脚本](../tools/evaluate_versions.py)会自动重试旧接口，输出仍使用整数。

所有请求均发往 `http://127.0.0.1:8080`。POST 请求使用 JSON，请设置 `Content-Type: application/json`。

| 请求 | 需要提交的代码 | 查看结果 |
|:--|:--|:--|
| `GET /versions` | 无 | `default`、`versions`、`stdx` |
| `POST /run_code` | 含 `main` 的完整程序 | `output` |
| `POST /evaluate_humaneval` | 函数实现，题号为整数 | `passed` |
| `POST /evaluate_classeval` | 类实现，题号为整数 | `passed` 和各组的 `run_result.status` |

所有 POST 请求都需要 `solution` 和 `timeout`。提交评测时还需提供 `id`。沙箱会追加测试代码，提交的函数或类中无需另写 `main`。每组测试的编译和执行共用 `timeout` 指定的秒数。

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

保持 HTTP 服务运行，在仓库根目录运行以下命令。批量脚本在工具链容器内直接运行验证器，仅用于可信的仓库参考答案。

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
