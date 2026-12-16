"""Load each suite once per worker, indexed by nonnegative integer task IDs."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "datasets"


def load_tests(path):
    by_id = {}
    with path.open(encoding="utf-8") as dataset:
        for line_number, line in enumerate(dataset, 1):
            row = json.loads(line)
            task_id = row["id"]
            if type(task_id) is not int or task_id < 0:
                raise ValueError(f"{path}:{line_number}: invalid task ID {task_id!r}")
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
