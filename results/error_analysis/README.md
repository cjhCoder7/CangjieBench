# Failure analysis

[← Home](../../README.md) · [中文](./README_zh.md) · [Example](#humaneval-11) · [Labels](#taxonomy) · [Fields](#file-formats)

## Most common errors

Across six models, **1,414** Text-to-Code solutions failed under direct prompting. Of these, 1,187 used syntax from another language. With the [Cangjie syntax guide](../../prompts/shared/syntax_rule.md), **944** solutions failed. API misuse was the most frequent error in this group (327 cases).

<p align="center">
    <img src="../../assets/figures/failures.svg" width="720" alt="Among failed solutions, foreign syntax fell from 83.9% to 30.0% and API misuse rose from 12.4% to 34.6%.">
</p>

<p align="center">
    Percentages use <a href="./glm-5.1/">glm-5.1</a> labels and count only <strong>failed solutions for each method</strong>.<br>
    Across all methods, 5,472 Text-to-Code solutions and 5,469 Code-to-Code solutions failed.
</p>

## HumanEval 11

[HumanEval 11](../../datasets/humaneval/cangjie/prompts/11.txt) requires a function that computes the bitwise XOR of two binary strings. In its [solution with the syntax guide](../text_to_code/syntax_constrained/gpt-5_HumanEval.jsonl#L12), GPT-5 also defined `main` to print the result of the example.

```cangjie
main() {
    println(string_xor("010", "110"))
}
```

The [test file](../../datasets/humaneval/cangjie/tests/11.cj) already defines `main`. The duplicate definition prevented compilation, so the tests never ran. The solution generated with document retrieval contained the same error.

The table lists the first compiler error for each GPT-5 Text-to-Code solution. Each method links to the corresponding evaluation record.

| Method | First compiler error |
|:--|:--|
| [Direct](../text_to_code/direct/gpt-5_HumanEval.jsonl.records.jsonl#L12) | Missing parentheses in `while i < n` |
| [RAG · Docs](../text_to_code/rag_doc/gpt-5_HumanEval_doc.jsonl.records.jsonl#L12) | Duplicate `main` |
| [RAG · Code](../text_to_code/rag_code/gpt-5_HumanEval_code.jsonl.records.jsonl#L12) | Called `a.length` as a function |
| [Syntax guide](../text_to_code/syntax_constrained/gpt-5_HumanEval.jsonl.records.jsonl#L12) | Duplicate `main` |
| [Codex CLI](../text_to_code/agent/Codex_gpt5_HumanEval.jsonl.records.jsonl#L12) | Missing braces after the `if` condition |

[Run the reference solution](../../README.md#harbor) · [Compare the prompts](../../prompts/README.md) · [Full results](../README.md)

## Trace a failure

Select the files for the same model, dataset and method, then look up the task by `id`. For direct prompting, HumanEval 11 appears on [line 12 of the evaluation records](../text_to_code/direct/gpt-5_HumanEval.jsonl.records.jsonl#L12), [line 9 of the primary annotations](./glm-5.1/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl#L9) and [line 12 of the second set of annotations](./kimi-k2.6/Text_to_Code__Direct__gpt-5_HumanEval.jsonl.llm_labels.jsonl#L12). Use `sample_key` to join the two annotation files.

## Taxonomy

Each failed solution has one label. The names below match the `label` values in the JSONL files.

- `SYNTAX_FOREIGN_CONSTRUCT`<br>
  Invalid syntax that mirrors another language (e.g. Python `for x in y`, Rust `|acc, x|` closures)
- `API_LIBRARY_MISUSE`<br>
  Unknown identifier or incorrect API usage, such as calling a property as a function
- `TYPE_MUTABILITY_MISUSE`<br>
  Type or mutability mismatch (e.g. assigning to an immutable variable, mixing `Int64` and `Float64`)
- `DUPLICATE_DEFINITION_OR_HARNESS_CONFLICT`<br>
  Redeclarations or harness conflicts (e.g. the model declares its own `main`)
- `RUNTIME_EXCEPTION`<br>
  Uncaught exception during execution
- `LOGIC_ERROR`<br>
  The program runs and produces an incorrect result
- `TIMEOUT`<br>
  Evaluation did not finish within the time budget

## Directory layout

```text
results/error_analysis/
├── glm-5.1/            # Primary annotator (used in the paper)
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── kimi-k2.6/          # Cross-check annotator
│   ├── <cell>.llm_labels.jsonl
│   └── <cell>.summary.json
├── README.md
└── README_zh.md
```

`<cell>` identifies the evaluation mode, method and input file. For example, `Text_to_Code__Direct__DeepSeek-V3_HumanEval.jsonl` corresponds to `results/text_to_code/direct/DeepSeek-V3_HumanEval.jsonl`.

## File formats

### `<cell>.llm_labels.jsonl`

Each row describes one failed sample. It preserves both the evaluator’s `failure_kind` (such as `compile_error` or `runtime_exception`) and the annotator’s `label`.

| Field | Description |
|:--|:--|
| `sample_key` | Hash identifying the sample |
| `input_jsonl` | Model output path relative to the repository root |
| `result_path_parts` | Path to the same file relative to `results/` |
| `records_file` | Original export filename with double underscores between components |
| `id` | Original task ID |
| `failure_kind` | Original failure type reported by the evaluator |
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

The study used glm-5.1 as the primary annotator and kimi-k2.6 for independent verification. The two models agreed on 99.3% of Text-to-Code labels ($\kappa = 0.989$) and 98.9% of Code-to-Code labels ($\kappa = 0.981$).
