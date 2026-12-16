# 数据集

[项目首页](../README_zh.md) · [English](./README.md) · [提示词模板](../prompts/README_zh.md) · [Harbor 任务](../tasks/) · [评测指南](../docs/evaluation_zh.md)

| 数据集 | 题量 | JSONL 文件 | 题号示例 | `test` 类型 |
|:--|--:|:--|:--|:--|
| HumanEval | 164 | [HumanEval_Cangjie.jsonl](./HumanEval_Cangjie.jsonl) | `11`，整数 | 一段测试源码 |
| ClassEval | 84 | [ClassEval_Cangjie.jsonl](./ClassEval_Cangjie.jsonl) | `"48"`，字符串 | 按执行顺序排列的测试源码数组 |

每行是一个 JSON 对象，包含 `id`、`prompt`、`solution` 和 `test`。给模型出题时使用 `prompt`。翻译任务还要提供同一题号的 Python 参考解。仓颉参考解 `solution` 和测试 `test` 仅用于评测。

## 按题号查找文件

| 文件 | HumanEval 11 | ClassEval 48 |
|:--|:--|:--|
| 题目 | [prompts/11.txt](./humaneval/cangjie/prompts/11.txt) | [prompts/48.cj](./classeval/cangjie/prompts/48.cj) |
| 仓颉参考解 | [solutions/11.cj](./humaneval/cangjie/solutions/11.cj) | [solutions/48.cj](./classeval/cangjie/solutions/48.cj) |
| 仓颉测试 | [tests/11.cj](./humaneval/cangjie/tests/11.cj) | [tests/48/](./classeval/cangjie/tests/48/) |
| Python 参考解 | [solutions/11.py](./humaneval/python/solutions/11.py) | [solutions/48.py](./classeval/python/solutions/48.py) |
| Harbor 任务 | [humaneval-11](../tasks/humaneval-11/) | [classeval-48](../tasks/classeval-48/) |

ClassEval 的测试按文件名中的数字排序，编号可以有间隔。例如[第 55 题](./classeval/cangjie/tests/55/)依次执行 `0.cj`、`1.cj` 和 `3.cj`。所有测试组通过后，整题才算通过。

## 修改题目

编辑 [HumanEval](./humaneval/cangjie/) 或 [ClassEval](./classeval/cangjie/) 下的仓颉源文件。若题意发生变化，请同步核对 Python 版本。修改 Harbor 的公共说明或脚本时，编辑[共享模板](../tools/harbor/)。

在仓库根目录执行以下命令，需要 Python 3.8 或更高版本。

```bash
python3 tools/build_tasks.py --write
python3 tools/build_tasks.py --check
```

`--write` 从仓颉源文件生成两份 JSONL 和顶层 `tasks/`，`--check` 只检查差异。脚本会报告多余的任务目录或测试文件，需逐项确认。提交时请同时包含源文件和生成结果。

[指定 SDK 生成 Harbor 任务](../docs/evaluation_zh.md#harbor)时，输出目录为 `build/harbor/<SDK>/tasks/`，不会覆盖这里的 JSONL 或顶层 `tasks/`。
