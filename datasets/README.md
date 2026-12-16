# Datasets

[Project home](../README.md) · [中文](./README_zh.md) · [Prompt templates](../prompts/README.md) · [Harbor tasks](../tasks/) · [Evaluation guide](../docs/evaluation.md)

| Dataset | Tasks | JSONL file | Example ID | `test` type |
|:--|--:|:--|:--|:--|
| HumanEval | 164 | [HumanEval_Cangjie.jsonl](./HumanEval_Cangjie.jsonl) | `11`, integer | One test program as a string |
| ClassEval | 84 | [ClassEval_Cangjie.jsonl](./ClassEval_Cangjie.jsonl) | `48`, integer | Array of test programs in execution order |

Each line contains one JSON object with `id`, `prompt`, `solution` and `test`. Give the model the `prompt` and, for translation tasks, the Python reference answer with the same ID. Reserve the Cangjie `solution` and `test` for evaluation.

## Task IDs

Both suites use nonnegative integers. The original numbering has gaps. Match records by dataset and ID, since HumanEval 48 and ClassEval 48 are different tasks.

| Format | Dataset | Task ID |
|:--|:--|:--|
| JSONL | Filename, such as `ClassEval_Cangjie.jsonl` | `"id": 48` |
| HTTP | Endpoint, such as `/evaluate_classeval` | `"id": 48` |
| Harbor | `metadata.suite = "ClassEval"` | `metadata.source_id = 48` |
| Pass@10 | Filename or `dataset` | `id` or `task_id`, both integers |

## Find a task by ID

| File | HumanEval 11 | ClassEval 48 |
|:--|:--|:--|
| Prompt | [prompts/11.txt](./humaneval/cangjie/prompts/11.txt) | [prompts/48.cj](./classeval/cangjie/prompts/48.cj) |
| Cangjie answer | [solutions/11.cj](./humaneval/cangjie/solutions/11.cj) | [solutions/48.cj](./classeval/cangjie/solutions/48.cj) |
| Cangjie tests | [tests/11.cj](./humaneval/cangjie/tests/11.cj) | [tests/48/](./classeval/cangjie/tests/48/) |
| Python answer | [solutions/11.py](./humaneval/python/solutions/11.py) | [solutions/48.py](./classeval/python/solutions/48.py) |
| Harbor task | [humaneval-11](../tasks/humaneval-11/) | [classeval-48](../tasks/classeval-48/) |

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
