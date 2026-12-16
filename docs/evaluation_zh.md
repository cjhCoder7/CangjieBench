<h1 align="center">CangjieBench · 评测指南</h1>

<p align="center"><a href="../README_zh.md">项目首页</a> · <a href="./evaluation.md">English</a> · <a href="./docker_zh.md">Docker</a> · <a href="#用参考答案验证两个数据集">HTTP</a> · <a href="#harbor">Harbor</a> · <a href="#接口说明">API</a> · <a href="#比对所有版本">全量验证</a></p>

在仓库根目录执行下方命令。通过 HTTP 提交代码前，请先[启动沙箱](./docker_zh.md#启动服务)。用 [Harbor](#harbor) 评测智能体时，直接运行任务即可，无需启动 HTTP 服务。

## 用参考答案验证两个数据集

HumanEval 的题号是整数，ClassEval 的题号是字符串。评测自己的实现时，将 `task["solution"]` 换成对应的仓颉源码。

```bash
python3 - <<'PY'
import json
from pathlib import Path
from urllib.request import Request, urlopen

for suite, task_id in [("HumanEval", 11), ("ClassEval", "48")]:
    path = Path("datasets") / f"{suite}_Cangjie.jsonl"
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

**预期输出**

```text
HumanEval 11 1.2.1 True [True]
ClassEval 48 1.2.1 True [True, True, True, True]
```

## Harbor

生成器使用 Python 3.8 或更高版本。uv 会为 Harbor 0.28.0 选用 Python 3.12。

工具链镜像不含参考答案和测试。生成的 Dockerfile 使用 `cangjie-toolchain:local`，因此拉取后需要为镜像添加这个本地标签。

```bash
docker pull cjhcoder7/cangjiebench:2.0.0
docker tag cjhcoder7/cangjiebench:2.0.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

预期得分为 **1.0**。将任务名换成 `classeval-48` 可验证类实现。每组测试限时 600 秒，任务总时限以各题的 `task.toml` 为准。逐组结果位于任务日志的 `verifier/groups.json`。

| 任务目录 | 用途 | 基础镜像 |
|:--|:--|:--|
| [`tasks/`](../tasks/) | 仓库自带的 248 道题，沿用分文件编译 | `cjhcoder7/cangjiebench:1.0.0` |
| `build/harbor/<SDK>/tasks/` | 用指定 SDK 运行，与 HTTP 共用判分程序 | `cangjie-toolchain:local` |

切换版本时，修改 `sdk` 并重新运行生成命令。各版本的任务分别保存，仓库中的 `tasks/` 保持不变。

## 接口说明

所有请求均发往 `http://127.0.0.1:8080`。POST 请求使用 JSON，请设置 `Content-Type: application/json`。

| 请求 | 需要提交的代码 | 查看结果 |
|:--|:--|:--|
| `GET /versions` | 无 | `default`、`versions`、`stdx` |
| `POST /run_code` | 含 `main` 的完整程序 | `output` |
| `POST /evaluate_humaneval` | 函数实现，题号为整数 | `passed` |
| `POST /evaluate_classeval` | 类实现，题号为字符串 | `passed` 和各组的 `run_result.status` |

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

排查失败时，先查看 `failure_kind`，再按组检查 `run_result.stderr` 和 `run_result.stdout`。如果提示 `missing_dataset_item`，请核对题号和类型，例如 ClassEval 要用 `"48"`。

## 比对所有版本

保持 HTTP 服务运行，在仓库根目录运行以下命令。批量脚本在工具链容器内直接运行验证器，仅用于可信的仓库参考答案。

```bash
docker pull cjhcoder7/cangjiebench:2.0.0
mkdir -p build/check
for sdk in $(python3 -c 'import json; print(*json.load(open("docker/sdk/versions.json")))'); do
  python3 tools/build_tasks.py --write --sdk-version "$sdk" || exit 1
done

python3 tools/evaluate_versions.py --jobs 8 --warnings > build/check/http.jsonl
docker run --rm -v "$PWD/build/harbor:/tasks:ro" \
  -v "$PWD/tools/evaluate_harbor.py:/check.py:ro" cjhcoder7/cangjiebench:2.0.0 \
  python /check.py /tasks --jobs 8 > build/check/harbor.jsonl

python3 tools/compare_evaluations.py build/check/http.jsonl build/check/harbor.jsonl \
  > build/check/summary.csv
```

成功时 `build/check/summary.csv` 中每个 SDK 应有 248 道题和 590 组匹配结果。比较器检查退出码、判分、配套库和警告。详见[评测报告](../results/sdk_compatibility/alignment.md)。
