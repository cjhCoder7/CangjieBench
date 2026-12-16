"""Flask and Gunicorn entry point for the CangjieBench evaluation API."""

import os
from pathlib import Path

from flask import Flask, jsonify, request

if __package__:
    from . import datasets, runner
else:  # python sandbox/app.py
    import datasets
    import runner

app = Flask(__name__)
SDK_VERSIONS, DEFAULT_SDK = runner.installed_sdks()
STDX_VERSIONS = {}
for sdk in SDK_VERSIONS:
    pin = Path(os.environ["CANGJIE_SDK_ROOT"]) / sdk / "stdx-version"
    if pin.is_file():
        STDX_VERSIONS[sdk] = pin.read_text().strip()
TESTS = {
    suite: datasets.load_tests(datasets.DATA_DIR / f"{suite}_Cangjie.jsonl")
    for suite in ("HumanEval", "ClassEval")
}
# Clients of the 2.0.0 sandbox sent ClassEval IDs as decimal strings.
LEGACY_CLASS_IDS = {str(key): key for key in TESTS["ClassEval"]}


def response(suite, runs=(), *, include_warnings=False, failure_kind="passed", message=""):
    """Preserve the single-run and ClassEval response formats."""
    if runs:
        failure_kind = next((r.failure_kind for r in runs if not r.passed), "passed")
        if suite != "ClassEval" and not runs[0].passed:
            run = runs[0]
            reason = (
                "compile and run timeout" if failure_kind == "timeout" else run.stderr or run.stdout
            )
            message = f"error: {reason}"

    result = {
        "message": message,
        "failure_kind": failure_kind,
        "run_result": {
            "status": [r.passed for r in runs] if runs else None,
            "failure_kind": [r.failure_kind for r in runs] if runs else None,
            "return_code": [r.return_code for r in runs] if runs else None,
            "stdout": [r.stdout for r in runs] if runs else None,
            "stderr": [r.stderr for r in runs] if runs else None,
        },
    }
    if include_warnings:
        result["run_result"]["warnings"] = [r.warnings for r in runs]
    if suite is None:
        result["output"] = runs[0].stdout if runs and runs[0].passed else None
    else:
        result["passed"] = failure_kind == "passed"
        if suite == "ClassEval" and runs:
            result["main_function_passed"] = runs[-1].passed
    return jsonify(result)


def evaluate(suite=None):
    answer = request.get_json()
    required = ("id", "timeout", "solution") if suite else ("timeout", "solution")
    for key in required:
        if not isinstance(answer, dict) or key not in answer:
            return response(suite, failure_kind="bad_request", message=f"error: '{key}'")

    solution, timeout = answer["solution"], answer["timeout"]
    if not isinstance(solution, str) or type(timeout) not in (int, float):
        return response(
            suite, failure_kind="bad_request", message="error: invalid solution or timeout"
        )
    version = answer.get("sdk_version", DEFAULT_SDK)
    if "sdk_version" in answer and version not in SDK_VERSIONS:
        available = ", ".join(SDK_VERSIONS) or "legacy only"
        return response(
            suite, failure_kind="bad_request",
            message=f"error: unknown sdk_version. Installed SDKs: {available}",
        )
    if suite is None:
        runs = [runner.run_case(solution, timeout, version)]
    else:
        task_id = answer["id"]
        if suite == "ClassEval" and isinstance(task_id, str):
            task_id = LEGACY_CLASS_IDS.get(task_id, task_id)
        if type(task_id) is not int or task_id not in TESTS[suite]:
            return response(
                suite, failure_kind="missing_dataset_item", message=f"error: {task_id} not found"
            )
        runs = [
            runner.run_group(solution, test, timeout, version)
            for test in TESTS[suite][task_id]
        ]
    result = response(suite, runs, include_warnings=answer.get("include_warnings") is True)
    if version:
        result.headers["X-Cangjie-Version"] = version
    if version in STDX_VERSIONS:
        result.headers["X-Cangjie-Stdx-Version"] = STDX_VERSIONS[version]
    return result


@app.get("/versions")
def versions():
    info = {"versions": SDK_VERSIONS, "default": DEFAULT_SDK}
    if STDX_VERSIONS:
        info["stdx"] = STDX_VERSIONS
    return jsonify(info)


@app.route("/evaluate_humaneval", methods=["POST"])
def evaluate_humaneval():
    return evaluate("HumanEval")


@app.route("/evaluate_classeval", methods=["POST"])
def evaluate_classeval():
    return evaluate("ClassEval")


@app.route("/run_code", methods=["POST"])
def run_code():
    return evaluate()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("APP_PORT", "8080")))
