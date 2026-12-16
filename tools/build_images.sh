#!/usr/bin/env bash
# Build both local targets from the same pinned releases. Nothing is pushed.
set -euo pipefail
cd "$(dirname "$0")/.."

args=(-f docker/Dockerfile --build-arg SDK_VERSIONS=all --build-arg WITH_STDX=1)
docker build "${args[@]}" --target toolchain -t cangjie-toolchain:aligned .
docker build "${args[@]}" --target sandbox -t cangjie-sandbox:aligned .
docker tag cangjie-toolchain:aligned cangjie-toolchain:local
