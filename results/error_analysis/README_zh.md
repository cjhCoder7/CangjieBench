# 失败原因分析

[← 首页](../../README_zh.md) · [English](./README.md) · [实例](#humaneval-11) · [分类体系](#分类体系) · [标注字段](#文件格式)

## 最常见的错误

在六个模型的文本生成代码实验中，直接提示下共有 **1,414** 份解答未通过评测，其中 1,187 份使用了其他语言的语法。加入[仓颉语法速查表](../../prompts/shared/syntax_rule.md)后，未通过评测的解答降至 **944** 份，其中最常见的错误是 API 误用（327 份）。

<p align="center">
    <img src="../../assets/figures/failures_zh.svg" width="720" alt="其他语言语法在失败样本中的占比从 83.9% 降至 30.0%，API 误用从 12.4% 升至 34.6%。">
</p>

<p align="center">
    各类错误的占比根据 <a href="./glm-5.1/">glm-5.1</a> 的标注计算，分母为<strong>对应方法下未通过评测的解答总数</strong>。<br>
    汇总所有方法后，文本生成代码和代码翻译分别有 5,472 份和 5,469 份解答未通过评测。
</p>

## HumanEval 11

[HumanEval 第 11 题](../../datasets/humaneval/cangjie/prompts/11.txt)要求实现一个函数，对两个二进制字符串逐位异或。使用语法约束提示时，GPT-5 在[生成的解答](../text_to_code/syntax_constrained/gpt-5_HumanEval.jsonl#L12)中额外定义了 `main` 函数，用于输出题目示例的计算结果。

```cangjie
main() {
    println(string_xor("010", "110"))
}
```

[测试文件](../../datasets/humaneval/cangjie/tests/11.cj)已定义 `main` 函数。重复定义导致编译失败，测试未能执行。采用文档检索时，生成的代码也出现了相同的错误。

下表列出 GPT-5 在五种方法下生成的代码所触发的首条编译错误。各方法的链接指向相应的逐题评测记录。

| 方法 | 首条编译错误 |
|:--|:--|
| [直接提示](../text_to_code/direct/gpt-5_HumanEval.jsonl.records.jsonl#L12) | `while i < n` 的条件缺少圆括号 |
| [文档检索](../text_to_code/rag_doc/gpt-5_HumanEval_doc.jsonl.records.jsonl#L12) | 重复定义 `main` |
| [代码检索](../text_to_code/rag_code/gpt-5_HumanEval_code.jsonl.records.jsonl#L12) | 将 `a.length` 作为函数调用 |
| [语法约束](../text_to_code/syntax_constrained/gpt-5_HumanEval.jsonl.records.jsonl#L12) | 重复定义 `main` |
| [Codex CLI](../text_to_code/agent/Codex_gpt5_HumanEval.jsonl.records.jsonl#L12) | `if` 条件后的代码块缺少花括号 |

[运行参考解](../../README_zh.md#harbor) · [对比提示词](../../prompts/README_zh.md) · [完整结果](../README_zh.md)

## 追踪一条失败记录

选定模型、数据集和方法后，按题目 `id` 查找标注。以直接提示为例，HumanEval 第 11 题分别位于[评测记录第 12 行](../text_to_code/direct/gpt-5_HumanEval.jsonl.records.jsonl#L12)、[主标注第 9 行](./glm-5.1/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl#L9)和[交叉标注第 12 行](./kimi-k2.6/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl#L12)。批量比对时，使用 `sample_key` 对齐两份标注。

## 分类体系

每份未通过评测的解答对应一个错误类别。以下列表给出 JSONL 文件中 `label` 字段的取值及其含义。

- `SYNTAX_FOREIGN_CONSTRUCT`<br>
  来自其他语言的无效语法（如 Python 的 `for x in y`、Rust 的 `|acc, x|` 闭包）
- `API_LIBRARY_MISUSE`<br>
  使用不存在的标识符或错误调用 API，例如将属性作为函数调用
- `TYPE_MUTABILITY_MISUSE`<br>
  类型或可变性不匹配（如对不可变变量赋值、混用 `Int64` 和 `Float64`）
- `DUPLICATE_DEFINITION_OR_HARNESS_CONFLICT`<br>
  重复声明或与评测框架冲突（如模型自行声明了 `main`）
- `RUNTIME_EXCEPTION`<br>
  运行时未捕获的异常
- `LOGIC_ERROR`<br>
  程序能够运行，但输出结果不正确
- `TIMEOUT`<br>
  评测未在规定时间内完成

## 目录结构

```text
results/error_analysis/
├── glm-5.1/            # 主标注器（论文中使用）
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── kimi-k2.6/          # 交叉验证标注器
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── README.md
└── README_zh.md
```

`<cell>` 由评测模式、方法和输入文件名组成。例如，`Text_to_Code__Direct__DeepSeek-V3_HumanEval.jsonl` 对应 `results/text_to_code/direct/DeepSeek-V3_HumanEval.jsonl`。

## 文件格式

### `<cell>.llm_labels.jsonl`

每行 JSON 对象对应一份未通过评测的解答。评测器返回的 `failure_kind`（如 `compile_error` 或 `runtime_exception`）与标注模型给出的 `label` 分开保存。

| 字段 | 描述 |
|:--|:--|
| `sample_key` | 样本哈希标识 |
| `input_jsonl` | 模型输出文件相对于仓库根目录的路径 |
| `result_path_parts` | 同一文件相对于 `results/` 的路径 |
| `records_file` | 原实验导出的记录文件名，保留双下划线分隔的命名方式 |
| `id` | 原始题目 ID |
| `failure_kind` | 评测器返回的原始失败类型 |
| `first_error_line` | 编译器或运行时输出的首行错误信息 |
| `label` | 上述分类体系中分配的类别 |
| `confidence` | `high` 或 `low` |
| `primary_evidence` | 支持该标注的代码片段 |
| `rationale` | 标注理由的简短说明 |
| `model` | 标注模型名称 |
| `usage` | 该次标注调用的 token 使用量 |

### `<cell>.summary.json`

每份文件汇总一组实验的标注。

| 字段 | 描述 |
|:--|:--|
| `expected_rows` / `actual_rows` | 样本计数（应一致） |
| `label_counts` | 各类别的样本数 |
| `confidence_counts` | 各置信度的样本数 |
| `status_counts` | 标注调用结果（`ok` 或错误） |

## 标注器一致性

论文采用 glm-5.1 的标注结果，并使用 kimi-k2.6 进行交叉验证。两个模型在文本生成代码任务上的标注一致率为 99.3%（$\kappa = 0.989$），在代码翻译任务上为 98.9%（$\kappa = 0.981$）。
