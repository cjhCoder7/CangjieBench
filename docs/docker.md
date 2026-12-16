# Docker images

[← Home](../README.md) · [中文](./docker_zh.md) · [Start](#start-the-server) · [Switch SDKs](#switch-cangjie-versions) · [Build](#build-from-source)

Both **Linux x86-64** images include the same 11 Cangjie SDKs, matching standard extensions (stdx) and grader.

| Docker Hub image | Use |
|:--|:--|
| [`cjhcoder7/cangjie-sandbox:latest`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Run Cangjie programs or [evaluate a local file](./evaluation.md#evaluate-a-local-file) |
| [`cjhcoder7/cangjiebench:latest`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Evaluate coding agents with [Harbor](./evaluation.md#harbor) |

## Start the server

This command pulls the latest image and sets the HTTP server's default SDK to `1.2.1`. The server executes submitted code, so the example binds only to localhost.

```bash
docker run --pull=always --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 -e CANGJIE_VERSION=1.2.1 \
  cjhcoder7/cangjie-sandbox:latest
```

Once the server starts, run `curl -fsS http://127.0.0.1:8080/versions` to see the default SDK, installed versions and matching stdx releases. Stop the service with `docker stop cangjie-sandbox`.

## Switch Cangjie versions

Each SDK loads its matching stdx libraries without an image rebuild. These examples select `1.1.5`.

| Scope | Setting | Where to verify |
|:--|:--|:--|
| One HTTP request | Add `"sdk_version": "1.1.5"` to the JSON body | Response headers `X-Cangjie-Version` and `X-Cangjie-Stdx-Version` |
| HTTP server | Start with `-e CANGJIE_VERSION=1.1.5` | `default` in `GET /versions` |
| Harbor | [Generate tasks](./evaluation.md#harbor) with `--sdk-version 1.1.5` | `version` in `verifier/groups.json` |

The request's `sdk_version` overrides the server default. To reproduce a run, record the image digest, SDK version and repository commit.

## Build from source

Run the [build script](../tools/build_images.sh) from the repository root. The build selects the newest installed SDK as the default.

```bash
bash tools/build_images.sh
```

- **HTTP** · Remove `--pull=always` from the [start command](#start-the-server) and use `cangjie-sandbox:aligned` as the image name.
- **Harbor** · The script sets the `cangjie-toolchain:local` tag. Skip the pull and tag commands when [generating SDK-specific tasks](./evaluation.md#harbor).

When building the [Dockerfile](../docker/Dockerfile) directly, pass `--build-arg SDK_VERSIONS="1.1.5 1.2.1"` to select a subset or `--build-arg WITH_STDX=0` for the standard library alone.

[SDK manifest](../docker/sdk/versions.json) · [stdx hashes](../docker/stdx/versions.json) · [Per-SDK results](../results/sdk_compatibility/alignment_en.md)
