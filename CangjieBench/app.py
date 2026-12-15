"""Flask and Gunicorn entry point for the CangjieBench evaluation API."""

import os

from flask import Flask, jsonify, request

if __package__:
    from .sandbox import datasets, runner
else:  # python app.py or gunicorn app:app in the Docker working directory
    from sandbox import datasets, runner

app = Flask(__name__)
TESTS = {
    suite: datasets.load_tests(datasets.DATA_DIR / f"{suite}_Cangjie.jsonl")
    for suite in ("HumanEval", "ClassEval")
}


def response(suite, runs=(), *, failure_kind="passed", message=""):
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
    if suite is None:
        return response(suite, [runner.run_case(solution, timeout)])

    task_id = answer["id"]
    if type(task_id) not in (str, int) or task_id not in TESTS[suite]:
        return response(
            suite, failure_kind="missing_dataset_item", message=f"error: {task_id} not found"
        )

    runs = [runner.run_case(solution + "\n" + test, timeout) for test in TESTS[suite][task_id]]
    return response(suite, runs)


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
