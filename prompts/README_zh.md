# 提示词模板

[← 首页](../README_zh.md) · [English](./README.md) · [实验结果](../results/README_zh.md) · [方法示意图](../assets/methods.png)

两类任务均要求模型输出仓颉源代码。文本生成代码（T2C）以题目描述为输入，代码翻译（C2C）还需提供 Python 参考解。翻译模板的文件名以 `_trans.md` 结尾。

| 实验方法 | T2C | C2C |
|:--|:--|:--|
| 直接提示 | [生成](./generation/prompt_direct.md) | [翻译](./translation/prompt_direct_trans.md) |
| 文档检索 | [生成](./generation/prompt_rag_doc.md) | [翻译](./translation/prompt_rag_doc_trans.md) |
| 代码检索 | [生成](./generation/prompt_rag_code.md) | [翻译](./translation/prompt_rag_code_trans.md) |
| 语法约束 | [生成](./generation/prompt_syntax_rule.md) | [翻译](./translation/prompt_syntax_rule_trans.md) |
| 智能体 | [生成](./generation/prompt_agent.md) | [翻译](./translation/prompt_agent_trans.md) |

## 构造提示词

以 [HumanEval 第 11 题](../datasets/humaneval/cangjie/prompts/11.txt)为例，将包含输入输出示例的完整题目描述填入 `{cangjie_question}`。在代码翻译任务中，还需将[该题的 Python 参考解](../datasets/humaneval/python/solutions/11.py)填入 `{python_code}`。仓颉参考解和测试用例仅用于评测。

<details>
<summary>构造包含仓颉语法速查表的翻译提示词</summary>

在仓库根目录运行以下 Python 代码可打印完整提示词，无需调用模型。

```python
from pathlib import Path

prompts = Path("prompts")
task = Path("datasets/humaneval")
template = (prompts / "translation/prompt_syntax_rule_trans.md").read_text(encoding="utf-8")
inputs = {
    "syntax_rule": prompts / "shared/syntax_rule.md",
    "python_code": task / "python/solutions/11.py",
    "cangjie_question": task / "cangjie/prompts/11.txt",
}
for key, path in inputs.items():
    template = template.replace("{" + key + "}", path.read_text(encoding="utf-8"))
print(template)
```

</details>

HumanEval 第 11 题的测试文件已定义 `main` 函数。GPT-5 生成的[五份解答中有两份](../results/error_analysis/README_zh.md#humaneval-11)重复定义了 `main`，导致编译失败。

## 各方法的输入

- **直接提示**使用题目描述。代码翻译任务还需提供 Python 参考解。
- **文档检索**将题目描述填入[关键词提取模板](./shared/prompt_rag_doc_key_word.md)中的 `{user_code_question}`。使用提取的关键词，通过 BM25 检索[语言手册](../corpora/documentation/manual/source_zh_cn/)和[标准库文档](../corpora/documentation/libs/std/)，将排名前三的结果填入 `{relative_doc}`。
- **代码检索**以题目描述为查询文本，通过 BM25 检索[代码语料库](../corpora/code/README_zh.md)，将排名前三的代码片段填入 `{relative_cangjie_code}`。
- **语法约束**将[仓颉语法速查表](./shared/syntax_rule.md)填入 `{syntax_rule}`。速查表涵盖 20 类语法规则，约 2,146 个 token。
- **智能体实验**使用 Codex CLI、Qwen Code CLI 或 iFlow CLI。模板中的 `CangjieCorpus/` 指向原实验环境的文档目录，从仓库根目录复现时，将它替换为 [`corpora/documentation/`](../corpora/documentation/)。
