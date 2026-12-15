# Prompt templates

[CangjieBench](../README.md) · [简体中文](./README_zh.md) · [Results](../Results/README.md) · [Method diagram](../assets/methods.png)

Text-to-Code (T2C) starts from the Cangjie task description. Code-to-Code (C2C) adds the Python reference implementation and uses a template ending in `_trans.md`. Both modes ask for Cangjie source code.

| Method | T2C | C2C |
|:--|:--|:--|
| Direct | [Generate](./prompt_direct.md) | [Translate](./prompt_direct_trans.md) |
| Syntax guide | [Generate](./prompt_syntax_rule.md) | [Translate](./prompt_syntax_rule_trans.md) |
| RAG · Docs | [Generate](./prompt_rag_doc.md) | [Translate](./prompt_rag_doc_trans.md) |
| RAG · Code | [Generate](./prompt_rag_code.md) | [Translate](./prompt_rag_code_trans.md) |
| Agent | [Generate](./prompt_agent.md) | [Translate](./prompt_agent_trans.md) |

## Fill in a task

For [HumanEval 11](../CangjieBench/HumanEval/Cangjie/Prompts/11.txt), put the prompt in `{cangjie_question}`. For translation, put the [matching Python implementation](../CangjieBench/HumanEval/Python/Solutions/11.py) in `{python_code}`. Keep examples in the prompt and leave out the Cangjie solution and evaluation tests.

<details>
<summary>Build a translation prompt with syntax guidance in Python</summary>

Run this from the repository root to inspect the full prompt without calling a model.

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

## What each method adds

- **Direct prompting** uses only the task inputs for the chosen mode.
- **Syntax guidance** fills `{syntax_rule}` with the [Cangjie syntax reference](./syntax_rule.md), which covers 20 categories in about 2,146 tokens.
- **Document retrieval** uses the [keyword prompt](./prompt_rag_doc_key_word.md) with `{user_code_question}`. Search the [language manual](../CangjieDocCorpus/manual/source_zh_cn/) and [standard library docs](../CangjieDocCorpus/libs/std/) with BM25, then put the top three matches in `{relative_doc}`.
- **Code retrieval** searches the [code corpus](../CangjieCodeCorpus/README.md) directly with the prompt. Put the top three BM25 matches in `{relative_cangjie_code}`.
- **Agents** use Codex CLI, Qwen Code CLI or iFlow CLI. The templates refer to `CangjieCorpus/` in the original experiment workspace. Adjust that path to the local documentation directory when reproducing a run.
