<h1 align="center">CangjieBench · Docker 使用指南</h1>

<p align="center"><a href="../README_zh.md">项目首页</a> · <a href="./docker.md">English</a> · <a href="#升级镜像">升级</a> · <a href="#启动服务">HTTP</a> · <a href="#切换仓颉版本">SDK</a> · <a href="#从源码构建">本地构建</a> · <a href="./evaluation_zh.md">评测指南</a></p>

| 目标 | Docker Hub 镜像 | 所需工具 |
|:--|:--|:--|
| [提交仓颉代码](#启动服务) | [`cjhcoder7/cangjie-sandbox:2.1.0`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Docker、curl |
| [评测编程智能体](./evaluation_zh.md#harbor) | [`cjhcoder7/cangjiebench:2.1.0`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Docker Compose、Python 3.8+、uv |

两个镜像共用 11 个 SDK、配套的 stdx 和判分程序。选择 HTTP 沙箱可以直接运行代码。使用 Harbor 时，还需在本地检出仓库。

> **镜像版本与 SDK 版本** · `latest` 在两个仓库中均指向 `2.1.0`。HTTP 默认使用 SDK `1.0.0`。下方示例选用 SDK `1.2.1`。

## 升级镜像

- **HTTP 沙箱**　用新镜像重新创建容器。两个数据集现在都可传整数题号，ClassEval 仍兼容旧格式 `"48"`。
- **Harbor**　拉取镜像后，按[评测指南](./evaluation_zh.md#harbor)更新 `cangjie-toolchain:local` 并重新生成任务。任务中的 `suite` 区分数据集，`source_id` 为整数。
- **复现实验**　两个仓库均保留 `2.0.0`。使用旧版 HTTP 接口时，ClassEval 题号仍需传字符串。

<details>
<summary>固定 2.1.0 镜像摘要，复现实验环境</summary>

两个镜像均面向 Linux x86-64，每份约需下载 3.95 GB，解压后约 12.1 GB。Docker 会复用共享层。如需固定本次发布的镜像，请按摘要拉取，并在 `docker run` 或 `docker tag` 中使用同一条 `仓库名@sha256:摘要` 引用。

```bash
docker pull cjhcoder7/cangjiebench@sha256:2cedc86cb13e1d3cb8d9644ff32d96b12df050e1aac509d1c6da9eba3578bc1e
docker pull cjhcoder7/cangjie-sandbox@sha256:52d3da801e3a48e539f15dba143a9027a57bbdfd8057876f7875a5aeedc66e04
```

</details>

## 启动服务

拉取 HTTP 沙箱并在后台启动。端口仅绑定本机，服务会执行请求中提交的代码，请在受控环境中使用。

```bash
docker pull cjhcoder7/cangjie-sandbox:2.1.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.1.0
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
  cjhcoder7/cangjie-sandbox:2.1.0
```

请求中的 `sdk_version` 优先于 `CANGJIE_VERSION`。运行 `docker stop cangjie-sandbox-alt` 停止第二个实例。

</details>

## 切换仓颉版本

镜像标签指定评测程序的版本。仓颉 SDK 可单独选择，stdx 随 SDK 自动切换。HTTP 请求中的 `sdk_version` 优先于服务默认值。

| 使用场景 | 如何选择 SDK 1.2.1 | 如何确认 |
|:--|:--|:--|
| 单次 HTTP 请求 | 在请求体中传 `"sdk_version": "1.2.1"` | 查看响应头 `X-Cangjie-Version` 与 `X-Cangjie-Stdx-Version` |
| HTTP 服务默认值 | 启动容器时传 `-e CANGJIE_VERSION=1.2.1` | 查看 `GET /versions` 的 `default` 字段 |
| Harbor 任务 | [生成任务](./evaluation_zh.md#harbor)时传 `--sdk-version 1.2.1` | 查看 `verifier/groups.json` 的 `version` 字段 |

### SDK 与 stdx 版本对照

| SDK 系列 | 可选版本 | stdx 配套规则 |
|:--|:--|:--|
| 1.0 LTS | `1.0.0`、`1.0.1`、`1.0.3`、`1.0.4`、`1.0.5`、`1.0.6` | `1.0.1` 配 `1.0.1.2`，其余版本追加 `.1` |
| 1.1 STS | `1.1.0`、`1.1.3`、`1.1.5` | 版本号追加 `.1` |
| 1.2 STS | `1.2.0`、`1.2.1` | 版本号追加 `.1` |

`GET /versions` 返回默认值、可用版本和 stdx 映射。三个 POST 接口都接受可选的 `sdk_version` 字符串。选择未安装的版本会返回 `bad_request`。设置 `"include_warnings": true` 后，`run_result.warnings` 按组返回编译警告。

[评测本地文件](./evaluation_zh.md#评测本地文件) · [用参考答案试跑](./evaluation_zh.md#用参考答案验证两个数据集) · [Harbor 任务](./evaluation_zh.md#harbor) · [接口说明](./evaluation_zh.md#接口说明) · [比对全部 SDK](./evaluation_zh.md#比对所有版本)

## 从源码构建

从仓库根目录运行[构建脚本](../tools/build_images.sh)。以下命令启动本地构建的 HTTP 沙箱，可直接用整数题号评测 HumanEval 和 ClassEval。若 8080 端口已被占用，请先停止已有服务或更改主机端口。

```bash
bash tools/build_images.sh
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cangjie-sandbox:aligned
```

脚本还会将 `cangjie-toolchain:aligned` 标记为 `cangjie-toolchain:local`，供 Harbor 使用。重跑[评测指南](./evaluation_zh.md#harbor)中的 `docker tag` 命令即可切回发布版。

[构建文件](../docker/Dockerfile)使用 [SDK 清单](../docker/sdk/versions.json)和 [stdx 校验值](../docker/stdx/versions.json)。脚本指定 `SDK_VERSIONS=all` 和 `WITH_STDX=1`。直接构建 `docker/Dockerfile` 时，默认安装 1.0.0 和 1.2.1。可传 `--build-arg SDK_VERSIONS="1.0.0 1.2.1"` 选择子集，或传 `--build-arg WITH_STDX=0` 仅安装标准库。建议使用 Buildx。

<details>
<summary>旧版沙箱 1.0 · 手动构建或加载归档</summary>

以下旧版流程使用 SDK 1.0.0 和静态 stdx 1.0.0.1。仅在复现原始环境时需要。从仓库根目录开始。

```bash
cd docker/legacy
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

确保 `cangjie/` 和 `linux_x86_64_llvm/` 都与 [Dockerfile](../docker/legacy/Dockerfile) 位于同一目录。

```bash
# 构建
cd ../..
docker build -f docker/legacy/Dockerfile -t cangjie-sandbox:1.0 .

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
