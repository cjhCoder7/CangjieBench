"""Install a pinned Linux x64 stdx dynamic library set alongside each selected SDK."""

import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RELEASES = "https://gitcode.com/Cangjie/cangjie_stdx/releases/download"
ROOT = Path("/opt/cangjie")


def install(sdk, version, digest):
    name = f"cangjie-stdx-linux-x64-{version}.zip"
    print(f"Cangjie {sdk.name} + stdx {version}", flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / name
        subprocess.run(
            [
                "curl", "-fsSL", "--retry", "3", "--connect-timeout", "20",
                "--speed-limit", "16384", "--speed-time", "30", "--max-time", "600",
                "-o", archive, f"{RELEASES}/v{version}/{name}",
            ],
            check=True,
        )
        with archive.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise SystemExit(f"stdx {version} failed SHA-256 verification")
        with zipfile.ZipFile(archive) as package:
            package.extractall(tmp)
        (library,) = Path(tmp).glob("linux_x86_64_*/dynamic/stdx")
        shutil.move(library, sdk / "stdx")
        (sdk / "stdx-version").write_text(version)


if __name__ == "__main__":
    pins = json.loads(Path(__file__).with_name("versions.json").read_text())
    by_sdk = {version.rsplit(".", 1)[0]: (version, sha) for version, sha in pins.items()}
    with ThreadPoolExecutor(4) as pool:
        jobs = [
            pool.submit(install, sdk, *by_sdk[sdk.name])
            for sdk in ROOT.iterdir() if sdk.is_dir()
        ]
        for job in jobs:
            job.result()
