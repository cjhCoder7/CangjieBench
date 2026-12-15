# 仓颉代码语料库

[CangjieBench](../README_zh.md) · [English](./README.md) · [代码检索提示词](../Prompts/README_zh.md) · [源仓库元数据](./repo_info.json)

截至 2025 年 11 月 10 日，论文的代码检索实验使用了 **30,341 个函数**和 **31,483 个类定义**。我们选取仓颉代码占比至少为 80% 的开源项目，使用仓颉的抽象语法树（AST）工具提取声明。

收集时没有限制 SDK 或编译器版本，以覆盖更多公开项目。检索到的示例可能使用与评测环境不同的语法。

## 仓库提供的文件

| 文件 | 用途 |
|:--|:--|
| [repo_info.json](./repo_info.json) | 实验使用的源仓库元数据 |
| [gitcode_crawl.py](./gitcode_crawl.py) | 搜索公开项目，将仓库和元数据保存到 `CangjieCode/` |
| [parse_func_class.cj](./parse_func_class.cj) | 解析一个 `.cj` 文件并提取函数和类的声明 |
| [parse_func_class](./parse_func_class) | 编译好的 Linux x86-64 解析工具 |

## 从源代码到检索记录

出于版权限制，仓库未提供处理后的 `functions.jsonl` 和 `classes.jsonl`。在本地重建语料时，请保留每个输入文件所属的仓库和相对路径。

1. 用 [gitcode_crawl.py](./gitcode_crawl.py) 获取源代码，或按[元数据](./repo_info.json)选择项目。重新搜索时，公开仓库列表可能已有变化。
2. 对每个 `.cj` 文件使用解析工具的 `--input` 选项。解析器把提取结果分别写入当前目录的 `functions/` 和 `classes/`。每个输入文件需单独使用一个输出目录，以免同名片段互相覆盖。
3. 将输出片段分别整理成两份 JSONL 文件。每行记录包含以下三个字段。

| 字段 | 含义 |
|:--|:--|
| `code` | 完整的函数或类声明 |
| `source_file` | 原始 `.cj` 文件路径 |
| `repo` | 源仓库名称 |
