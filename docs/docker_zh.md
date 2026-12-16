# Docker 镜像

[← 首页](../README_zh.md) · [English](./docker.md) · [启动](#启动服务) · [切换 SDK](#切换仓颉版本) · [构建](#从源码构建)

两个镜像均适用于 **Linux x86-64**，内置 11 个仓颉 SDK、配套的标准扩展库（stdx）和同一套判分程序。

| Docker Hub 镜像 | 用途 |
|:--|:--|
| [`cjhcoder7/cangjie-sandbox:latest`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | 运行仓颉程序、[评测本地文件](./evaluation_zh.md#评测本地文件) |
| [`cjhcoder7/cangjiebench:latest`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | 用 [Harbor](./evaluation_zh.md#harbor) 评测编程智能体 |

## 启动服务

以下命令拉取最新镜像，将 HTTP 服务的默认 SDK 设为 `1.2.1`。服务会执行提交的代码，示例仅监听本机端口。

```bash
docker run --pull=always --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 -e CANGJIE_VERSION=1.2.1 \
  cjhcoder7/cangjie-sandbox:latest
```

服务启动后，运行 `curl -fsS http://127.0.0.1:8080/versions` 查看默认 SDK、可用版本和 stdx 对照表。用 `docker stop cangjie-sandbox` 停止服务。

## 切换仓颉版本

stdx 随 SDK 自动切换，无需重新构建镜像。以 `1.1.5` 为例。

| 范围 | 设置 | 查看实际版本 |
|:--|:--|:--|
| 单次 HTTP 请求 | 在 JSON 中加入 `"sdk_version": "1.1.5"` | 响应头 `X-Cangjie-Version` 和 `X-Cangjie-Stdx-Version` |
| HTTP 服务 | 启动时传入 `-e CANGJIE_VERSION=1.1.5` | `GET /versions` 的 `default` 字段 |
| Harbor | [生成任务](./evaluation_zh.md#harbor)时传入 `--sdk-version 1.1.5` | `verifier/groups.json` 的 `version` 字段 |

请求中的 `sdk_version` 优先于服务默认值。复现实验时，请记录镜像摘要、SDK 版本和仓库提交号。

## 从源码构建

在仓库根目录运行[构建脚本](../tools/build_images.sh)。镜像默认使用已安装的最高版本 SDK。

```bash
bash tools/build_images.sh
```

- **HTTP**　从[启动命令](#启动服务)中去掉 `--pull=always`，将镜像名换为 `cangjie-sandbox:aligned`。
- **Harbor**　脚本已设置 `cangjie-toolchain:local` 标签，直接[生成指定 SDK 的任务](./evaluation_zh.md#harbor)即可。

直接使用 [Dockerfile](../docker/Dockerfile) 构建时，可用 `--build-arg SDK_VERSIONS="1.1.5 1.2.1"` 选择版本，或用 `--build-arg WITH_STDX=0` 仅安装标准库。

[SDK 清单](../docker/sdk/versions.json) · [stdx 校验值](../docker/stdx/versions.json) · [逐版本验证结果](../results/sdk_compatibility/alignment.md)
