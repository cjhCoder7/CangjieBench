# Docker 镜像

[← 首页](../README_zh.md) · [English](./docker.md) · [启动](#启动服务) · [SDK](#切换仓颉版本) · [构建](#从源码构建) · [评测](./evaluation_zh.md)

两个 **Linux x86-64** 镜像共用 11 个仓颉 SDK、配套的标准扩展库（stdx）和判分程序。按评测方式选择镜像即可。

| Docker Hub 镜像 | 用途 |
|:--|:--|
| [cangjie-sandbox](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | [启动 HTTP 服务](#启动服务)，用 Docker 和 curl 提交代码 |
| [cangjiebench](https://hub.docker.com/r/cjhcoder7/cangjiebench) | [运行 Harbor 任务](./evaluation_zh.md#harbor)，需本地仓库、Docker Compose、Python 3.8+ 和 uv |

镜像标签 `2.1.0` 指定评测程序版本。HTTP 服务默认使用 SDK `1.0.0`，示例显式指定 `1.2.1`。在已安装的 [SDK 之间切换](#切换仓颉版本)时，无需重新构建镜像。

## 升级镜像

- **HTTP 沙箱**　拉取新镜像后，用它重新创建容器。两个数据集均使用整数题号，ClassEval 仍接受旧客户端发送的数字字符串，如 `"48"`。
- **Harbor**　拉取新镜像后，[更新本地标签并重新生成任务](./evaluation_zh.md#harbor)。任务元数据中的 `suite` 表示数据集，`source_id` 为整数题号。
- **旧版兼容**　如需使用 `2.0.0` 镜像，请将 ClassEval 的题号作为字符串提交。

发布时，两个镜像的 `latest` 标签均指向 `2.1.0`。为便于复现，请固定使用版本号或镜像摘要，并记录 SDK 版本和仓库提交号。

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

stdx 随 SDK 自动切换。以 SDK `1.2.1` 为例，HTTP 支持按请求或按服务指定版本，Harbor 则在生成任务时指定版本。

- **单次请求**　在 JSON 中设置 `"sdk_version": "1.2.1"`，优先于服务默认值。响应头 `X-Cangjie-Version` 和 `X-Cangjie-Stdx-Version` 给出实际使用的版本。
- **服务默认值**　启动容器时传入 `-e CANGJIE_VERSION=1.2.1`。通过 `GET /versions` 的 `default` 字段确认。
- **Harbor**　[生成任务](./evaluation_zh.md#harbor)时传入 `--sdk-version 1.2.1`。在任务日志的 `verifier/groups.json` 中查看 `version`。

### SDK 与 stdx 版本对照

| SDK 系列 | 可选版本 |
|:--|:--|
| 1.0 LTS | `1.0.0`、`1.0.1`、`1.0.3`、`1.0.4`、`1.0.5`、`1.0.6` |
| 1.1 STS | `1.1.0`、`1.1.3`、`1.1.5` |
| 1.2 STS | `1.2.0`、`1.2.1` |

SDK `1.0.1` 配套 stdx `1.0.1.2`。其余版本在 SDK 版本号后追加 `.1`，如 `1.2.1` 配套 `1.2.1.1`。详见[逐版本验证结果](../results/sdk_compatibility/alignment.md)。

`GET /versions` 返回默认值、可用版本和 stdx 映射。三个 POST 接口都接受可选的 `sdk_version` 字符串。选择未安装的版本会返回 `bad_request`。设置 `"include_warnings": true` 后，`run_result.warnings` 按组返回编译警告。

[评测本地文件](./evaluation_zh.md#评测本地文件) · [验证参考解](./evaluation_zh.md#用参考答案验证两个数据集) · [Harbor 任务](./evaluation_zh.md#harbor) · [接口说明](./evaluation_zh.md#接口说明) · [比对全部 SDK](./evaluation_zh.md#比对所有版本)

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
