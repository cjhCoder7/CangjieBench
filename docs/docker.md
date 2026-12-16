# Docker images

[← Home](../README.md) · [中文](./docker_zh.md) · [Start](#start-the-server) · [SDKs](#switch-cangjie-versions) · [Build](#build-from-source)

Both images run on **Linux x86-64** and use the same grader. Each includes 11 Cangjie SDKs and the matching standard library extensions (stdx).

| Docker Hub | Workflow |
|:--|:--|
| [cangjie-sandbox](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Run code or [grade a file](./evaluation.md#evaluate-a-local-file) over HTTP |
| [cangjiebench](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Test coding agents with [Harbor](./evaluation.md#harbor) |

## Start the server

Start the sandbox with SDK `1.2.1` as the default. The sandbox executes submitted code, so the example binds the port to localhost.

```bash
docker run --pull=always --rm -d \
  --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 \
  -e CANGJIE_VERSION=1.2.1 \
  cjhcoder7/cangjie-sandbox:latest
```

Once the service starts, check the active configuration.

```bash
curl -fsS --retry 5 \
  --retry-connrefused \
  http://127.0.0.1:8080/versions
```

Expect `default` to be `1.2.1`. The `versions` field lists installed SDKs and `stdx` maps each SDK to its extension release. If the connection fails, check `docker logs cangjie-sandbox`.

Keep the server running for the [HTTP examples](./evaluation.md#evaluate-a-local-file). Stop it with `docker stop cangjie-sandbox` when finished.

## Switch Cangjie versions

You can switch among installed SDKs without rebuilding the image. Each SDK loads its matching stdx library.

To use SDK `1.1.5` for **one HTTP request**, set `sdk_version` in the request body.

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

The server default stays at `1.2.1`. Check the response headers to confirm which versions ran.

```text
X-Cangjie-Version: 1.1.5
X-Cangjie-Stdx-Version: 1.1.5.1
```

- To change the **server default**, recreate the container with `-e CANGJIE_VERSION=1.1.5`. Check `default` in `GET /versions`.
- For **Harbor**, [generate tasks for the chosen SDK](./evaluation.md#harbor) with `--sdk-version 1.1.5`. Check `version` in the trial log at `verifier/groups.json`.

For reproducibility, record the image digest, SDK version and repository commit. The `latest` tag can change.

## Build from source

Run the [build script](../tools/build_images.sh) from the repository root. It builds both images with all SDKs and stdx libraries. The highest installed SDK version is the default.

```bash
bash tools/build_images.sh
```

The script tags the HTTP image as `cangjie-sandbox:aligned` and the toolchain as both `cangjie-toolchain:aligned` and `cangjie-toolchain:local`.

<details>
<summary>Run the local images or build a subset of SDKs</summary>

Stop the earlier sandbox first if it still uses port 8080 or the same container name.

```bash
docker run --rm -d \
  --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:aligned
```

For [Harbor](./evaluation.md#harbor), skip the pull and tag commands. Start with the SDK selection step to use the local toolchain.

When building the [Dockerfile](../docker/Dockerfile) directly, pass `--build-arg SDK_VERSIONS="1.1.5 1.2.1"` to select a subset or `--build-arg WITH_STDX=0` to use only the standard library.

</details>

[SDK manifest](../docker/sdk/versions.json) · [stdx hashes](../docker/stdx/versions.json) · [SDK report](../results/sdk_compatibility/alignment_en.md)
