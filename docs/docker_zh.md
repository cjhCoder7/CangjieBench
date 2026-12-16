# Docker 镜像

[← 首页](../README_zh.md) · [English](./docker.md) · [启动](#启动服务) · [切换 SDK](#切换仓颉版本) · [构建](#从源码构建)

两个镜像均适用于 **Linux x86-64**，内置 11 个仓颉 SDK 及配套的标准扩展库（stdx），共用同一套判分程序。

| Docker Hub | 用途 |
|:--|:--|
| [cangjie-sandbox](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | 通过 HTTP 运行代码或[评测文件](./evaluation_zh.md#评测本地文件) |
| [cangjiebench](https://hub.docker.com/r/cjhcoder7/cangjiebench) | 用 [Harbor](./evaluation_zh.md#harbor) 评测编程智能体 |

## 启动服务

启动沙箱并将默认 SDK 设为 `1.2.1`。沙箱会执行提交的代码，因此示例仅将端口绑定到本机回环地址。

```bash
docker run --pull=always --rm -d \
  --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 \
  -e CANGJIE_VERSION=1.2.1 \
  cjhcoder7/cangjie-sandbox:latest
```

服务启动后，查询当前配置。

```bash
curl -fsS --retry 5 \
  --retry-connrefused \
  http://127.0.0.1:8080/versions
```

`default` 应为 `1.2.1`。`versions` 列出已安装的 SDK，`stdx` 给出各 SDK 配套的标准扩展库版本。若连接失败，可运行 `docker logs cangjie-sandbox` 查看启动日志。

运行 [HTTP 评测示例](./evaluation_zh.md#评测本地文件)时请保持服务运行。使用完毕后执行 `docker stop cangjie-sandbox`。

## 切换仓颉版本

切换已安装的 SDK 无需重新构建镜像，stdx 会随 SDK 自动切换。

为**单次 HTTP 请求**指定 SDK 时，在请求体中设置 `sdk_version`。以下示例使用 `1.1.5`。

```bash
url=http://127.0.0.1:8080
curl -i "$url/run_code" \
  -H 'Content-Type: application/json' \
  -d '{
    "solution": "main() { println(42) }",
    "sdk_version": "1.1.5",
    "timeout": 30
  }'
```

服务默认版本仍为 `1.2.1`。可从响应头确认本次请求实际使用的版本。

```text
X-Cangjie-Version: 1.1.5
X-Cangjie-Stdx-Version: 1.1.5.1
```

- 要更改 **HTTP 服务默认值**，请用 `-e CANGJIE_VERSION=1.1.5` 重新创建容器，再查看 `GET /versions` 的 `default` 字段。
- 要为 **Harbor** 指定版本，请在[生成任务](./evaluation_zh.md#harbor)时传入 `--sdk-version 1.1.5`，再查看任务日志 `verifier/groups.json` 中的 `version` 字段。

`latest` 标签会随镜像发布而更新。为便于复现，请记录镜像摘要、SDK 版本和仓库提交号。

## 从源码构建

在仓库根目录运行[构建脚本](../tools/build_images.sh)。脚本为两个镜像安装清单中的全部 SDK 及配套的 stdx，默认使用已安装的最高版本 SDK。

```bash
bash tools/build_images.sh
```

HTTP 镜像的本地标签为 `cangjie-sandbox:aligned`。工具链镜像有两个标签，分别为 `cangjie-toolchain:aligned` 和 `cangjie-toolchain:local`。

<details>
<summary>运行本地镜像或仅构建指定版本</summary>

如果之前启动的沙箱仍占用端口 8080 或相同的容器名，请先停止该容器。

```bash
docker run --rm -d \
  --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:aligned
```

使用本地工具链运行 [Harbor](./evaluation_zh.md#harbor) 时，直接从指定 SDK 的步骤开始，跳过 `docker pull` 和 `docker tag`。

直接使用 [Dockerfile](../docker/Dockerfile) 构建时，可传入 `--build-arg SDK_VERSIONS="1.1.5 1.2.1"` 选择版本，或传入 `--build-arg WITH_STDX=0` 仅安装标准库。

</details>

[SDK 清单](../docker/sdk/versions.json) · [stdx 校验值](../docker/stdx/versions.json) · [验证报告](../results/sdk_compatibility/alignment.md)
