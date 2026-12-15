# Prompt templates

[← Home](../README.md) · [中文](./README_zh.md) · [Results](../Results/README.md) · [Method diagram](../assets/methods.png)

Both tasks require Cangjie source code. Text-to-Code (T2C) uses the problem statement. Code-to-Code (C2C) also includes a Python reference solution. Translation templates have the suffix `_trans.md`.

| Method | T2C | C2C |
|:--|:--|:--|
| Direct | [Generate](./prompt_direct.md) | [Translate](./prompt_direct_trans.md) |
| RAG · Docs | [Generate](./prompt_rag_doc.md) | [Translate](./prompt_rag_doc_trans.md) |
| RAG · Code | [Generate](./prompt_rag_code.md) | [Translate](./prompt_rag_code_trans.md) |
| Syntax guide | [Generate](./prompt_syntax_rule.md) | [Translate](./prompt_syntax_rule_trans.md) |
| Agent | [Generate](./prompt_agent.md) | [Translate](./prompt_agent_trans.md) |

## Preparing a prompt

For [HumanEval 11](../CangjieBench/HumanEval/Cangjie/Prompts/11.txt), replace `{cangjie_question}` with the full problem statement, including the examples. For Code-to-Code, replace `{python_code}` with the [Python reference solution](../CangjieBench/HumanEval/Python/Solutions/11.py). Reserve the Cangjie reference solution and tests for evaluation.

<details>
<summary>Build a translation prompt with the Cangjie syntax guide</summary>

Run this Python example from the repository root to print the prompt without calling a model.

```python
from pathlib import Path

prompts = Path("Prompts")
task = Path("CangjieBench/HumanEval")
template = (prompts / "prompt_syntax_rule_trans.md").read_text(encoding="utf-8")
inputs = {
    "syntax_rule": prompts / "syntax_rule.md",
    "python_code": task / "Python/Solutions/11.py",
    "cangjie_question": task / "Cangjie/Prompts/11.txt",
}
for key, path in inputs.items():
    template = template.replace("{" + key + "}", path.read_text(encoding="utf-8"))
print(template)
```

</details>

The tests for HumanEval 11 already define `main`. In [two of the five GPT-5 solutions](../Error_Analysis/README.md#humaneval-11), an additional `main` caused a compilation error.

## Inputs by method

- **Direct prompting** uses the problem statement and, for translation, the Python reference solution.
- **Document retrieval** uses the [keyword extraction prompt](./prompt_rag_doc_key_word.md). Insert the problem statement into `{user_code_question}`. Use the resulting keywords to search the [language manual](../CangjieDocCorpus/manual/source_zh_cn/) and [standard library documentation](../CangjieDocCorpus/libs/std/) with BM25. Insert the top three matches into `{relative_doc}`.
- **Code retrieval** uses the problem statement as the BM25 query against the [code corpus](../CangjieCodeCorpus/README.md). Insert the top three matches into `{relative_cangjie_code}`.
- **Syntax guidance** adds the [Cangjie syntax guide](./syntax_rule.md) at `{syntax_rule}`. It covers 20 categories of syntax rules in about 2,146 tokens.
- **Agent experiments** use Codex CLI, Qwen Code CLI or iFlow CLI. The templates refer to the documentation directory `CangjieCorpus/` in the original workspace. Replace it with the path to your local copy.
