# 数据集

[← 首页](../README_zh.md) · [English](./README.md) · [提示词](../prompts/README_zh.md) · [任务](../tasks/) · [评测](../docs/evaluation_zh.md)

每份 JSONL 文件对应一个数据集，每行是一道题。点击数据集名称即可查看原始文件。

| 数据集 | 题数 | `test` 字段 |
|:--|--:|:--|
| [HumanEval](./HumanEval_Cangjie.jsonl) | 164 | 字符串 |
| [ClassEval](./ClassEval_Cangjie.jsonl) | 84 | 字符串数组 |

每条记录包含 `id`、`prompt`、`solution` 和 `test`。代码生成使用 `prompt` 中的题目描述。代码翻译还需提供同一题号的 Python 参考解。仓颉参考解 `solution` 和测试代码 `test` 仅用于评测。HumanEval 的 `test` 包含一个测试程序，ClassEval 的 `test` 按执行顺序保存各组测试代码。

## 题号

两个数据集都使用非负整数，保留原始编号，允许有间隔。HumanEval 48 和 ClassEval 48 是两道不同的题。关联数据时应同时匹配**数据集名和题号**。

以 ClassEval 48 为例，以下四种格式均使用整数 `48`。

- **JSONL**　在 `ClassEval_Cangjie.jsonl` 中查找 `"id": 48`。
- **HTTP**　向 `/evaluate_classeval` 提交 `"id": 48`。旧版客户端参见[题号兼容性说明](../docs/evaluation_zh.md#接口说明)。
- **Harbor**　[任务元数据](../tasks/classeval-48/task.toml)中的 `suite` 为 `"ClassEval"`，`source_id` 为 `48`。
- **Pass@10**　从文件名或 `dataset` 字段确定数据集，题号见 `id` 或 `task_id`。

## 按题号查找文件

| 题号 | 相关文件 |
|:--|:--|
| HumanEval 11 | [题目](./humaneval/cangjie/prompts/11.txt) · [参考解](./humaneval/cangjie/solutions/11.cj) · [测试](./humaneval/cangjie/tests/11.cj)<br>[Python](./humaneval/python/solutions/11.py) · [Harbor](../tasks/humaneval-11/) |
| ClassEval 48 | [题目](./classeval/cangjie/prompts/48.cj) · [参考解](./classeval/cangjie/solutions/48.cj) · [测试](./classeval/cangjie/tests/48/)<br>[Python](./classeval/python/solutions/48.py) · [Harbor](../tasks/classeval-48/) |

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
