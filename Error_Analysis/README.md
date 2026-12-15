# Failure analysis

[CangjieBench](../README.md) · [简体中文](./README_zh.md) · [Results](../Results/README.md) · [Label fields](#file-formats)

## Which errors remain after adding syntax guidance?

Across six models, direct prompting produced **1,414** failed Text-to-Code solutions. Of these, 1,187 used syntax from another language. With the [Cangjie syntax reference](../Prompts/syntax_rule.md), the number of failures fell to **944**. API misuse became the most common category, with 327 cases.

<p align="center">
    <img src="../assets/figures/failures.svg" width="720" alt="Among failed solutions, foreign syntax fell from 83.9% to 30.0% and API misuse rose from 12.4% to 34.6%.">
</p>

Each column uses the **failed solutions for that method** as its denominator. The chart uses [glm-5.1](./glm-5.1/) labels. Across all methods, the release includes 5,472 Text-to-Code failures and 5,469 Code-to-Code failures.

## Trace a failure

For GPT-5 on HumanEval with direct prompting, find a failed task’s `id` in the [evaluation records](../Results/Text_to_Code/Direct/gpt-5_HumanEval.jsonl.records.jsonl), then look it up in the [primary labels](./glm-5.1/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl) and [cross-check labels](./kimi-k2.6/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl). Join the two sets of labels on `sample_key` because row order can differ.

## Taxonomy

Each failed sample has one label. The full field names below match the JSONL records.

| Label | Description |
|:--|:--|
| `SYNTAX_FOREIGN_CONSTRUCT` | Invalid syntax that mirrors another language (e.g. Python `for x in y`, Rust `\|acc, x\|` closures) |
| `API_LIBRARY_MISUSE` | Non-existent identifier or wrong call shape (e.g. calling `substring()` which Cangjie does not expose) |
| `TYPE_MUTABILITY_MISUSE` | Type or mutability mismatch (e.g. assigning to an immutable variable, mixing `Int64` and `Float64`) |
| `DUPLICATE_DEFINITION_OR_HARNESS_CONFLICT` | Redeclarations or harness conflicts (e.g. the model declares its own `main`) |
| `RUNTIME_EXCEPTION` | Uncaught exception during execution |
| `LOGIC_ERROR` | Code compiles and runs but produces wrong output |
| `TIMEOUT` | Evaluation did not finish within the time budget |

## Directory layout

```text
Error_Analysis/
├── glm-5.1/            # Primary annotator (used in the paper)
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── kimi-k2.6/          # Cross-check annotator
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── README.md
└── README_zh.md
```

`<cell>` follows the same flat naming as the evaluation records in `Results/`, e.g. `Text_to_Code__Direct__DeepSeek-V3_HumanEval.jsonl`.

## File formats

### `<cell>.llm_labels.jsonl`

Each row describes one failed sample.

| Field | Description |
|:--|:--|
| `sample_key` | Hash identifying the sample |
| `input_jsonl` | Relative path to the generation file |
| `id` | Original task ID |
| `failure_kind` | Raw failure kind from the evaluator (`compile_error`, `runtime_exception`, etc.) |
| `first_error_line` | First line of compiler or runtime error output |
| `label` | Assigned category from the taxonomy above |
| `confidence` | `high` or `low` |
| `primary_evidence` | Snippet supporting the label |
| `rationale` | Short explanation of the label |
| `model` | Annotator model name |
| `usage` | Token usage for this annotation call |

### `<cell>.summary.json`

Each summary aggregates one run.

| Field | Description |
|:--|:--|
| `expected_rows` / `actual_rows` | Sample counts (should match) |
| `label_counts` | Number of samples per category |
| `confidence_counts` | Number of samples per confidence level |
| `status_counts` | Annotation call outcomes (`ok` / error) |

## Annotator agreement

The two annotators (glm-5.1 and kimi-k2.6) agree on 99.3% of T2C labels ($\kappa = 0.989$) and 98.9% of C2C labels ($\kappa = 0.981$). The paper reports glm-5.1 as the primary annotator. The kimi-k2.6 model serves as a cross-check.
