# 提示词模板

[CangjieBench](../README_zh.md) · [English](./README.md) · [实验结果](../Results/README_zh.md) · [方法示意图](../assets/methods.png)

文本生成代码（T2C）使用仓颉题目。代码翻译（C2C）额外提供 Python 参考解，模板文件以 `_trans.md` 结尾。两种模式都要求输出仓颉源码。

| 实验方法 | T2C | C2C |
|:--|:--|:--|
| 直接提示 | [生成](./prompt_direct.md) | [翻译](./prompt_direct_trans.md) |
| 语法约束 | [生成](./prompt_syntax_rule.md) | [翻译](./prompt_syntax_rule_trans.md) |
| 文档检索 | [生成](./prompt_rag_doc.md) | [翻译](./prompt_rag_doc_trans.md) |
| 代码检索 | [生成](./prompt_rag_code.md) | [翻译](./prompt_rag_code_trans.md) |
| 智能体 | [生成](./prompt_agent.md) | [翻译](./prompt_agent_trans.md) |

## 填入一道题

以 [HumanEval 第 11 题](../CangjieBench/HumanEval/Cangjie/Prompts/11.txt) 为例，将题目填入 `{cangjie_question}`。翻译时，将[同题 Python 代码](../CangjieBench/HumanEval/Python/Solutions/11.py)填入 `{python_code}`。保留题目自带的示例，避免把仓颉参考解或评测测试用例发给模型。

<details>
<summary>查看 Python 示例，生成带语法约束的翻译提示词</summary>

在仓库根目录运行以下代码可打印完整提示词，无需调用模型。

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

## 各方法使用的额外信息

- **直接提示**只使用所选模式的题目输入。
- **语法约束**将[仓颉语法速查表](./syntax_rule.md)填入 `{syntax_rule}`。这份速查表包含 20 类语法规则，约 2,146 个 token。
- **文档检索**先用[关键词提取提示词](./prompt_rag_doc_key_word.md)处理 `{user_code_question}`，再用 BM25 从[语言手册](../CangjieDocCorpus/manual/source_zh_cn/)和[标准库文档](../CangjieDocCorpus/libs/std/)检索前三条结果，填入 `{relative_doc}`。
- **代码检索**直接用题目检索[代码语料库](../CangjieCodeCorpus/README_zh.md)，将 BM25 返回的前三个示例填入 `{relative_cangjie_code}`。
- **智能体**实验使用 Codex CLI、Qwen Code CLI 或 iFlow CLI。模板中的 `CangjieCorpus/` 是实验工作目录里的文档路径。复现时请换成实际的语料路径。
