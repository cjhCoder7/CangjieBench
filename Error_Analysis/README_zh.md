# 失败原因分析

[CangjieBench](../README_zh.md) · [English](./README.md) · [实验结果](../Results/README_zh.md) · [标注字段](#文件格式)

## 加入语法速查表后，哪些错误仍然常见？

在六个模型的 Text-to-Code 实验中，直接提示产生了 **1,414** 份失败解答，其中 1,187 份使用了其他语言的语法。加入[仓颉语法速查表](../Prompts/syntax_rule.md)后，失败解答降至 **944** 份，最常见的错误变成了 API 误用（327 份）。

<p align="center">
    <img src="../assets/figures/failures_zh.svg" width="720" alt="其他语言语法在失败样本中的占比从 83.9% 降至 30.0%，API 误用从 12.4% 升至 34.6%。">
</p>

图中使用 [glm-5.1](./glm-5.1/) 的标注。每列的分母是该方法的**失败样本数**。所有方法共收录 5,472 份文本生成代码失败样本和 5,469 份代码翻译失败样本。

## 追踪一条失败记录

以 GPT-5 直接生成 HumanEval 代码为例，先在[逐题评测记录](../Results/Text_to_Code/Direct/gpt-5_HumanEval.jsonl.records.jsonl)中找到一条失败记录，再用 `id` 查找对应的[主标注](./glm-5.1/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl)和[交叉标注](./kimi-k2.6/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl)。两份标注可以按 `sample_key` 对齐，文件中的行号可能不同。

## 分类体系

每份失败解答对应一个标签。

| 标签 | 描述 |
|:--|:--|
| `SYNTAX_FOREIGN_CONSTRUCT` | 来自其他语言的无效语法（如 Python 的 `for x in y`、Rust 的 `\|acc, x\|` 闭包） |
| `API_LIBRARY_MISUSE` | 不存在的标识符或错误的调用方式（如调用 Cangjie 未暴露的 `substring()`） |
| `TYPE_MUTABILITY_MISUSE` | 类型或可变性不匹配（如对不可变变量赋值、混用 `Int64` 和 `Float64`） |
| `DUPLICATE_DEFINITION_OR_HARNESS_CONFLICT` | 重复声明或与评测框架冲突（如模型自行声明了 `main`） |
| `RUNTIME_EXCEPTION` | 运行时未捕获的异常 |
| `LOGIC_ERROR` | 代码编译运行通过但输出错误 |
| `TIMEOUT` | 评测未在时间预算内完成 |

## 目录结构

```text
Error_Analysis/
├── glm-5.1/            # 主标注器（论文中使用）
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── kimi-k2.6/          # 交叉验证标注器
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── README.md
└── README_zh.md
```

`<cell>` 的命名与 `Results/` 中评测记录一致，如 `Text_to_Code__Direct__DeepSeek-V3_HumanEval.jsonl`。

## 文件格式

### `<cell>.llm_labels.jsonl`

每行 JSON 对象对应一份失败解答。

| 字段 | 描述 |
|:--|:--|
| `sample_key` | 样本哈希标识 |
| `input_jsonl` | 生成文件的相对路径 |
| `id` | 原始题目 ID |
| `failure_kind` | 评测器返回的原始失败类型（`compile_error`、`runtime_exception` 等） |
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

两个标注器（glm-5.1 和 kimi-k2.6）在 T2C 标签上的一致率为 99.3%（$\kappa = 0.989$），在 C2C 标签上为 98.9%（$\kappa = 0.981$）。论文以 glm-5.1 为主标注器，kimi-k2.6 用于交叉验证。
