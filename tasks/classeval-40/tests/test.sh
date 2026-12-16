#!/usr/bin/env bash
set -eu
exec python3 /opt/bench/sandbox/verify.py /workspace/main.cj /tests /logs/verifier
