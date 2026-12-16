#!/bin/bash
set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="${1:-.}"

# Each SDK uses its own optional stdx libraries. Legacy images use the static libraries below.
if [[ -n "${CANGJIE_SDK_ROOT:-}" ]]; then
    version="${2:?missing SDK version}"
    [[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 2
    source "$CANGJIE_SDK_ROOT/$version/cangjie/envsetup.sh"
    cd "$WORK_DIR"
    flags=()
    lib="$CANGJIE_SDK_ROOT/$version/stdx"
    if [[ -d "$lib" ]]; then
        export LD_LIBRARY_PATH="$lib:$LD_LIBRARY_PATH"
        flags=(--import-path "$lib" -L "$lib")
        for so in "$lib"/libstdx.*.so; do
            name=${so##*/lib}
            # Fuzz libraries require a separate instrumented build.
            [[ "$name" == stdx.fuzz.* ]] && continue
            flags+=("-l${name%.so}")
        done
    fi
    cjc -j 1 main.cj "${flags[@]}" -o main 2>compiler.log || {
        cat compiler.log >&2
        exit 1
    }
    exec ./main
fi

source "${BASE_DIR}/cangjie/envsetup.sh"
export CANGJIE_STDX_PATH="${BASE_DIR}/linux_x86_64_llvm/static/stdx"
export LD_LIBRARY_PATH="${BASE_DIR}/cangjie/runtime/lib/linux_x86_64_llvm:${LD_LIBRARY_PATH}"

cd "${WORK_DIR}"
cjc main.cj -L "$CANGJIE_STDX_PATH" \
    -lstdx.encoding.json -lstdx.serialization.serialization -lstdx.net.http \
    -lstdx.net.tls -lstdx.logger -lstdx.log -lstdx.encoding.url \
    -lstdx.encoding.json.stream -lstdx.crypto.keys -lstdx.crypto.x509 \
    -lstdx.encoding.hex -lstdx.encoding.base64 -lstdx.crypto.crypto \
    -lstdx.crypto.digest -lstdx.compress.zlib -lstdx.compress -ldl \
    --import-path "$CANGJIE_STDX_PATH"

./main
