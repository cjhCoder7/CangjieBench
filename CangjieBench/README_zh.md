<h1 align="center">CangjieBench · Docker 使用指南</h1>

<p align="center"><a href="../README_zh.md">项目首页</a> · <a href="./README.md">English</a> · <a href="#启动服务">HTTP</a> · <a href="#切换仓颉版本">SDK</a> · <a href="#harbor">Harbor</a> · <a href="#接口说明">API</a> · <a href="#比对所有版本">全量验证</a></p>

| 目标 | Docker Hub 镜像 | 所需工具 |
|:--|:--|:--|
| [提交仓颉代码](#启动服务) | [`cjhcoder7/cangjie-sandbox:2.0.0`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Docker、curl |
| [评测编程智能体](#harbor) | [`cjhcoder7/cangjiebench:2.0.0`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Docker Compose、Python 3.8+、uv |

两个镜像共用 11 个 SDK、配套的 stdx 和判分程序。选择 HTTP 沙箱可以直接运行代码。使用 Harbor 时，还需在本地检出仓库。

> **镜像版本与 SDK 版本** · `latest` 当前指向镜像 `2.0.0`。HTTP 默认使用 SDK `1.0.0`。下方示例均显式选择 SDK `1.2.1`。

<details>
<summary>固定 2.0.0 镜像摘要，复现实验环境</summary>

两个镜像均面向 Linux x86-64，每份约需下载 3.95 GB，解压后约 12.1 GB。Docker 会复用共享层。如需固定本次发布的镜像，请按摘要拉取，并在 `docker run` 或 `docker tag` 中使用同一条 `仓库名@sha256:摘要` 引用。

```bash
docker pull cjhcoder7/cangjiebench@sha256:fa8635521918b735f0e6dfd769383f456a6302209ca6e71c8f6bb17967fa7287
docker pull cjhcoder7/cangjie-sandbox@sha256:f7e8af1b55c7cacf36e12c7f2e8fb5d8c43b0f036de966916a0947aa7a6b7179
```

</details>

## 启动服务

拉取 HTTP 沙箱并在后台启动。端口仅绑定本机，服务会执行请求中提交的代码，请在受控环境中使用。

```bash
docker pull cjhcoder7/cangjie-sandbox:2.0.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.0.0
```

等服务启动后，查看版本列表并验证编译器。

```bash
curl -fsS http://127.0.0.1:8080/versions
curl -i http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{"sdk_version":"1.2.1","solution":"main() { println(42) }","timeout":30}'
```

响应头应包含 `X-Cangjie-Version: 1.2.1` 和 `X-Cangjie-Stdx-Version: 1.2.1.1`。程序输出为 `42` 加换行。首次请求若连接失败，可用 `docker logs cangjie-sandbox` 查看启动进度。使用完毕后运行 `docker stop cangjie-sandbox`。

<details>
<summary>更改默认 SDK、主机端口和并发数</summary>

以下示例在端口 9000 启动第二个实例。容器默认使用 4 个 Gunicorn 工作进程，每个进程 2 个线程，内部端口为 8080。

```bash
docker run --rm -d --name cangjie-sandbox-alt \
  -p 127.0.0.1:9000:8080 -e CANGJIE_VERSION=1.2.1 \
  -e GUNICORN_WORKERS=6 -e GUNICORN_THREADS=4 \
  cjhcoder7/cangjie-sandbox:2.0.0
```

请求中的 `sdk_version` 优先于 `CANGJIE_VERSION`。运行 `docker stop cangjie-sandbox-alt` 停止第二个实例。

</details>

## 切换仓颉版本

| SDK 系列 | 可选版本 | stdx 配套规则 |
|:--|:--|:--|
| 1.0 LTS | `1.0.0`、`1.0.1`、`1.0.3`、`1.0.4`、`1.0.5`、`1.0.6` | `1.0.1` 配 `1.0.1.2`，其余版本追加 `.1` |
| 1.1 STS | `1.1.0`、`1.1.3`、`1.1.5` | 版本号追加 `.1` |
| 1.2 STS | `1.2.0`、`1.2.1` | 版本号追加 `.1` |

`GET /versions` 返回默认值、可用版本和 stdx 映射。三个 POST 接口都接受可选的 `sdk_version` 字符串。选择未安装的版本会返回 `bad_request`。设置 `"include_warnings": true` 后，`run_result.warnings` 按组返回编译警告。

### 用参考答案验证两个数据集

在仓库根目录运行示例。HumanEval 的题号是整数，ClassEval 的题号是字符串。评测自己的实现时，将 `task["solution"]` 换成对应的仓颉源码。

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

**预期输出**

```text
HumanEval 11 1.2.1 True [True]
ClassEval 48 1.2.1 True [True, True, True, True]
```

## Harbor

从仓库根目录运行以下命令。生成器使用 Python 3.8 或更高版本。uv 会为 Harbor 0.28.0 选用 Python 3.12。

工具链镜像不含参考答案和测试。生成的 Dockerfile 使用 `cangjie-toolchain:local`，因此拉取后需要为镜像添加这个本地标签。

```bash
docker pull cjhcoder7/cangjiebench:2.0.0
docker tag cjhcoder7/cangjiebench:2.0.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/CangjieBench-harbor/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

预期得分为 **1.0**。将任务名换成 `classeval-48` 可验证类实现。切换版本时，从 `sdk=...` 开始重跑。每组测试限时 600 秒，任务总时限以各题的 `task.toml` 为准。逐组结果位于任务日志的 `verifier/groups.json`。

> **任务目录** · 多版本任务位于 `build/harbor/<版本>/CangjieBench-harbor/`。仓库中原有的 `CangjieBench-harbor/` 继续使用 `cjhcoder7/cangjiebench:1.0.0` 和分文件编译方式。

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

成功时 `build/check/summary.csv` 中每个 SDK 应有 248 道题和 590 组匹配结果。比较器检查退出码、判分、配套库和警告。详见[评测报告](../Results/sdk_compatibility/alignment.md)。

## 从源码构建

从仓库根目录运行 `bash tools/build_images.sh`。这会生成 `cangjie-toolchain:aligned` 和 `cangjie-sandbox:aligned`，并把 Harbor 使用的本地别名指向新构建的工具链。重跑 Docker Hub 的 `docker tag` 命令可切回发布版。

[构建文件](./Dockerfile.multi)使用 [SDK 清单](./docker/sdks.json)和 [stdx 校验值](./stdx/sha256.json)。脚本指定 `SDK_VERSIONS=all` 和 `WITH_STDX=1`。直接使用 Dockerfile.multi 时，默认安装 1.0.0 和 1.2.1。可传 `--build-arg SDK_VERSIONS="1.0.0 1.2.1"` 选择子集，或传 `--build-arg WITH_STDX=0` 仅安装标准库。建议使用 Buildx。

<details>
<summary>旧版沙箱 1.0 · 手动构建或加载归档</summary>

以下旧版流程使用 SDK 1.0.0 和静态 stdx 1.0.0.1。仅在复现原始环境时需要。从仓库根目录开始。

```bash
cd CangjieBench
```

**方式一 · 加载本地归档**

```bash
# 加载镜像
docker load -i cangjie-sandbox.tar

# 验证
docker images | grep cangjie-sandbox
```

加载后请确认镜像标签为 `cangjie-sandbox:1.0`。

**方式二 · 从源码构建**

构建镜像需要适用于 Linux x86-64 的仓颉 SDK 和标准扩展库。两者均需单独下载。

**1. 仓颉 SDK 1.0.0**

从[仓颉官网](https://cangjie-lang.cn/en/download/1.0.0)下载 SDK，或运行以下命令。解压后的目录名应为 `cangjie`。

```bash
# 下载
wget "https://cangjie-lang.cn/v1/files/auth/downLoad?nsId=142267&fileName=cangjie-sdk-linux-x64-1.0.0.tar.gz&objectKey=68637fc53bcda926055851db" \
  -O cangjie-sdk-linux-x64-1.0.0.tar.gz

# 解压
tar xvf cangjie-sdk-linux-x64-1.0.0.tar.gz
```

**2. 标准扩展库 stdx 1.0.0.1**

从 [GitCode](https://gitcode.com/Cangjie/cangjie_stdx/releases/v1.0.0.1) 下载标准扩展库，或运行以下命令。

```bash
# 下载
wget https://gitcode.com/Cangjie/cangjie_stdx/releases/download/v1.0.0.1/cangjie-stdx-linux-x64-1.0.0.1.zip

# 解压
unzip cangjie-stdx-linux-x64-1.0.0.1.zip
```

**3. 构建并检查镜像**

确保 `cangjie/` 和 `linux_x86_64_llvm/` 都与 [Dockerfile](./Dockerfile) 位于同一目录。

```bash
# 构建
docker build -t cangjie-sandbox:1.0 .

# 验证
docker image ls
# REPOSITORY          TAG
# cangjie-sandbox     1.0
```

任选一种方式准备好镜像后，运行以下命令启动旧版服务。

```bash
docker run --rm -p 127.0.0.1:8080:8080 cangjie-sandbox:1.0
```

</details>
