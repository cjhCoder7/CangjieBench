<h1 align="center">CangjieBench · Docker guide</h1>

<p align="center"><a href="../README.md">Project home</a> · <a href="./docker_zh.md">中文</a> · <a href="#upgrade-the-images">Upgrade</a> · <a href="#start-the-server">HTTP</a> · <a href="#switch-cangjie-versions">SDK</a> · <a href="#build-from-source">Build</a> · <a href="./evaluation.md">Evaluation</a></p>

| Goal | Docker Hub image | Tools |
|:--|:--|:--|
| [Run Cangjie code](#start-the-server) | [`cjhcoder7/cangjie-sandbox:2.1.0`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Docker, curl |
| [Evaluate a coding agent](./evaluation.md#harbor) | [`cjhcoder7/cangjiebench:2.1.0`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Docker Compose, Python 3.8+, uv |

Both images share 11 SDKs, their stdx libraries and the grader. You can run the HTTP example with Docker and curl. Harbor needs a local checkout.

> **Image and SDK versions** · Both `latest` tags point to `2.1.0`. The HTTP default is SDK `1.0.0`. The examples below select SDK `1.2.1` explicitly.

## Upgrade the images

- **HTTP sandbox**　Recreate the container with the new image. Both datasets accept integer IDs. ClassEval still accepts strings such as `"48"` from older clients.
- **Harbor**　After pulling the image, [update the local tag and regenerate tasks](./evaluation.md#harbor). The task metadata now identifies each dataset by `suite` and stores `source_id` as an integer.
- **Reproducibility**　Both repositories retain the `2.0.0` tag. Its HTTP service still requires string IDs for ClassEval.

<details>
<summary>Pin the 2.1.0 image digests for reproducible runs</summary>

Each Linux x86-64 image is about 3.95 GB compressed and 12.1 GB locally. Docker reuses shared layers. To pin this release, pull by digest and use the same `repository@sha256:digest` reference in `docker run` or `docker tag`.

```bash
docker pull cjhcoder7/cangjiebench@sha256:2cedc86cb13e1d3cb8d9644ff32d96b12df050e1aac509d1c6da9eba3578bc1e
docker pull cjhcoder7/cangjie-sandbox@sha256:52d3da801e3a48e539f15dba143a9027a57bbdfd8057876f7875a5aeedc66e04
```

</details>

## Start the server

Pull the HTTP sandbox and start it in the background. The port binds to localhost. Use a controlled environment because the service executes submitted code.

```bash
docker pull cjhcoder7/cangjie-sandbox:2.1.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.1.0
```

Once the service starts, list the SDKs and check the compiler.

```bash
curl -fsS http://127.0.0.1:8080/versions
curl -i http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{"sdk_version":"1.2.1","solution":"main() { println(42) }","timeout":30}'
```

Expect the headers `X-Cangjie-Version: 1.2.1` and `X-Cangjie-Stdx-Version: 1.2.1.1` and the output `42` followed by a newline. If the first connection fails, check `docker logs cangjie-sandbox`. Stop the server with `docker stop cangjie-sandbox`.

<details>
<summary>Change the default SDK, host port and concurrency</summary>

This example starts a second instance on port 9000. The defaults are 4 Gunicorn workers, 2 threads per worker and port 8080 inside the container.

```bash
docker run --rm -d --name cangjie-sandbox-alt \
  -p 127.0.0.1:9000:8080 -e CANGJIE_VERSION=1.2.1 \
  -e GUNICORN_WORKERS=6 -e GUNICORN_THREADS=4 \
  cjhcoder7/cangjie-sandbox:2.1.0
```

The request field `sdk_version` takes precedence over `CANGJIE_VERSION`. Stop this instance with `docker stop cangjie-sandbox-alt`.

</details>

## Switch Cangjie versions

The image tag selects the evaluator release. Select the Cangjie SDK separately. Each SDK loads its matching stdx library. The `sdk_version` request field overrides the HTTP server default.

| Scope | Select SDK 1.2.1 | Verify the selection |
|:--|:--|:--|
| One HTTP request | Set `"sdk_version": "1.2.1"` in the JSON body | Read the `X-Cangjie-Version` and `X-Cangjie-Stdx-Version` response headers |
| HTTP server default | Start the container with `-e CANGJIE_VERSION=1.2.1` | Read `default` in `GET /versions` |
| Harbor task | [Generate tasks](./evaluation.md#harbor) with `--sdk-version 1.2.1` | Read `version` in `verifier/groups.json` |

### SDK and stdx versions

| SDK series | Available versions | Matching stdx |
|:--|:--|:--|
| 1.0 LTS | `1.0.0`, `1.0.1`, `1.0.3`, `1.0.4`, `1.0.5`, `1.0.6` | `1.0.1` uses `1.0.1.2`. Append `.1` to all others. |
| 1.1 STS | `1.1.0`, `1.1.3`, `1.1.5` | Append `.1` to the SDK version. |
| 1.2 STS | `1.2.0`, `1.2.1` | Append `.1` to the SDK version. |

`GET /versions` returns the default SDK, available versions and stdx mapping. All three POST endpoints accept an optional `sdk_version` string. Unavailable versions return `bad_request`. Set `"include_warnings": true` to receive compiler warnings per group in `run_result.warnings`.

[Evaluate a local file](./evaluation.md#evaluate-a-local-file) · [Try the reference answers](./evaluation.md#check-both-datasets-with-reference-answers) · [Harbor tasks](./evaluation.md#harbor) · [API](./evaluation.md#api) · [Compare all SDKs](./evaluation.md#compare-all-versions)

## Build from source

Run the [build script](../tools/build_images.sh) from the repository root. The following commands start a local HTTP sandbox that accepts integer IDs for both datasets. If port 8080 is in use, stop the other instance or choose another host port.

```bash
bash tools/build_images.sh
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cangjie-sandbox:aligned
```

The script also tags `cangjie-toolchain:aligned` as `cangjie-toolchain:local` for Harbor. Repeat the `docker tag` command in the [evaluation guide](./evaluation.md#harbor) to switch back to the published image.

The [Dockerfile](../docker/Dockerfile) uses the [SDK manifest](../docker/sdk/versions.json) and [stdx hashes](../docker/stdx/versions.json). The script passes `SDK_VERSIONS=all` and `WITH_STDX=1`. Direct builds default to SDKs 1.0.0 and 1.2.1. Use `--build-arg SDK_VERSIONS="1.0.0 1.2.1"` for a subset or `--build-arg WITH_STDX=0` for the standard library alone. Buildx is recommended.

<details>
<summary>Legacy sandbox 1.0 · Build manually or load an archive</summary>

This optional workflow reproduces the original environment with SDK 1.0.0 and static stdx 1.0.0.1. Start at the repository root.

```bash
cd docker/legacy
```

**Option A · Load an archive**

```bash
# Load image
docker load -i cangjie-sandbox.tar

# Verify
docker images | grep cangjie-sandbox
```

Check that the loaded image has the tag `cangjie-sandbox:1.0`.

**Option B · Build from source**

Building the image requires the Cangjie SDK and standard extensions for Linux x86-64. Download both packages separately.

**1. Cangjie SDK 1.0.0**

Download the SDK from the [official website](https://cangjie-lang.cn/en/download/1.0.0) or run the commands below. The extracted directory must be named `cangjie`.

```bash
# Download
wget "https://cangjie-lang.cn/v1/files/auth/downLoad?nsId=142267&fileName=cangjie-sdk-linux-x64-1.0.0.tar.gz&objectKey=68637fc53bcda926055851db" \
  -O cangjie-sdk-linux-x64-1.0.0.tar.gz

# Extract
tar xvf cangjie-sdk-linux-x64-1.0.0.tar.gz
```

**2. Standard extensions (stdx) 1.0.0.1**

Download the standard extensions from [GitCode](https://gitcode.com/Cangjie/cangjie_stdx/releases/v1.0.0.1) or run the commands below.

```bash
# Download
wget https://gitcode.com/Cangjie/cangjie_stdx/releases/download/v1.0.0.1/cangjie-stdx-linux-x64-1.0.0.1.zip

# Extract
unzip cangjie-stdx-linux-x64-1.0.0.1.zip
```

**3. Build and verify the image**

Verify that `cangjie/` and `linux_x86_64_llvm/` are in the same directory as the [Dockerfile](../docker/legacy/Dockerfile).

```bash
# Build
cd ../..
docker build -f docker/legacy/Dockerfile -t cangjie-sandbox:1.0 .

# Verify
docker image ls
# REPOSITORY          TAG
# cangjie-sandbox     1.0
```

After either option, start the legacy service.

```bash
docker run --rm -p 127.0.0.1:8080:8080 cangjie-sandbox:1.0
```

</details>
