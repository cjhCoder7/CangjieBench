"""Install the requested Linux x86-64 SDKs in a clean Docker build layer."""

import hashlib
import json
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def install(root, versions):
    releases = json.loads(Path(__file__).with_name("versions.json").read_text())
    if versions == ["all"]:
        versions = list(releases)
    if not versions or not set(versions) <= releases.keys():
        raise SystemExit(f"Choose one or more SDKs from {', '.join(releases)}")

    def install_one(version):
        release = releases[version]
        dest = root / version
        print(f"Installing Cangjie {version}", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "sdk.tar.gz"
            subprocess.run(
                [
                    "curl", "-fsSL", "--retry", "3", "--connect-timeout", "20",
                    "--speed-limit", "16384", "--speed-time", "30", "--max-time", "600",
                    "-o", archive, release["url"],
                ],
                check=True,
            )
            with archive.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != release["sha256"]:
                    raise SystemExit(f"SDK {version} failed SHA-256 verification")
            with tarfile.open(archive) as tar:
                tar.extractall(dest, filter="data")
        subprocess.run(
            ["bash", "-ec", 'source "$1/envsetup.sh" && cjc -v', "verify", dest / "cangjie"],
            check=True,
        )

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(install_one, dict.fromkeys(versions)))
    latest = max(versions, key=lambda version: tuple(map(int, version.split("."))))
    (root / "default").write_text(latest)


if __name__ == "__main__":
    install(Path("/opt/cangjie"), sys.argv[1].split())
