# Datasets

[← Home](../README.md) · [中文](./README_zh.md) · [Prompts](../prompts/README.md) · [Tasks](../tasks/) · [Run](../docs/evaluation.md)

Each dataset is a JSONL file with one task per line. The dataset names link to the files.

| Dataset | Tasks | `test` field |
|:--|--:|:--|
| [HumanEval](./HumanEval_Cangjie.jsonl) | 164 | String |
| [ClassEval](./ClassEval_Cangjie.jsonl) | 84 | Array of strings |

Each record contains `id`, `prompt`, `solution` and `test`. Use the problem statement in `prompt` for generation. For translation, also supply the Python reference solution with the same ID. Reserve the Cangjie `solution` and `test` for evaluation. The `test` field contains one test program for HumanEval and an ordered array of test programs for ClassEval.

## Task IDs

Both datasets retain their original nonnegative integer IDs, which can have gaps. HumanEval 48 and ClassEval 48 are different tasks. Join records on **dataset name and task ID**.

For example, ClassEval 48 uses the integer `48` in all four formats.

- **JSONL** stores `"id": 48` in `ClassEval_Cangjie.jsonl`.
- **HTTP** accepts `"id": 48` at `/evaluate_classeval`. See [ID compatibility](../docs/evaluation.md#api) for older clients.
- **Harbor** stores `suite = "ClassEval"` and `source_id = 48` in the [task metadata](../tasks/classeval-48/task.toml).
- **Pass@10** identifies the dataset by filename or `dataset` and the task by `id` or `task_id`.

## Find a task by ID

| Task | Files |
|:--|:--|
| HumanEval 11 | [Prompt](./humaneval/cangjie/prompts/11.txt) · [Solution](./humaneval/cangjie/solutions/11.cj) · [Tests](./humaneval/cangjie/tests/11.cj)<br>[Python](./humaneval/python/solutions/11.py) · [Harbor](../tasks/humaneval-11/) |
| ClassEval 48 | [Prompt](./classeval/cangjie/prompts/48.cj) · [Solution](./classeval/cangjie/solutions/48.cj) · [Tests](./classeval/cangjie/tests/48/)<br>[Python](./classeval/python/solutions/48.py) · [Harbor](../tasks/classeval-48/) |

ClassEval runs test files in numeric order. For example, [task 55](./classeval/cangjie/tests/55/) runs `0.cj`, `1.cj` and `3.cj`. Gaps are allowed. A task passes only when every group passes.

## Edit a task

Edit the Cangjie sources under [HumanEval](./humaneval/cangjie/) or [ClassEval](./classeval/cangjie/). If the specification changes, check the Python version as well. For instructions or scripts shared by Harbor tasks, edit the [templates](../tools/harbor/).

Run these commands from the repository root with Python 3.8 or later.

```bash
python3 tools/build_tasks.py --write
python3 tools/build_tasks.py --check
```

`--write` generates both JSONL files and the top-level `tasks/` from the Cangjie sources. `--check` reports differences without writing. Review any extra task directories or test files the generator reports. Commit source changes and generated files together.

[Selecting an SDK for Harbor](../docs/evaluation.md#harbor) writes to `build/harbor/<SDK>/tasks/`, leaving the JSONL files and the top-level `tasks/` untouched.
