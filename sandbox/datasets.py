"""Load the tests once per worker, preserving the JSON type of each task ID."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "datasets"


def load_tests(path):
    by_id = {}
    with path.open(encoding="utf-8") as dataset:
        for line_number, line in enumerate(dataset, 1):
            row = json.loads(line)
            task_id = row["id"]
            if task_id in by_id:
                raise ValueError(f"{path}:{line_number}: duplicate task ID {task_id!r}")
            tests = row["test"]
            if isinstance(tests, str):
                tests = [tests]
            if (
                not isinstance(tests, list)
                or not tests
                or not all(isinstance(t, str) and t.strip() for t in tests)
            ):
                raise ValueError(f"{path}:{line_number}: invalid tests for task {task_id!r}")
            by_id[task_id] = tests
    return by_id
