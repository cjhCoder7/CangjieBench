# 仓颉代码语料库

[← 首页](../../README_zh.md) · [English](./README.md) · [检索提示词](../../prompts/README_zh.md) · [源仓库](./repo_info.json)

代码检索实验使用了 **30,341 个函数**和 **31,483 个类定义**，数据采集截至 2025 年 11 月 10 日。我们选取仓颉代码占比不低于 80% 的开源仓库，使用仓颉抽象语法树（AST）工具提取函数和类的声明。

采集时未限定 SDK 或编译器版本，因此部分代码片段的语法可能与评测环境所用版本存在差异。

## 仓库提供的文件

| 文件 | 用途 |
|:--|:--|
| [repo_info.json](./repo_info.json) | 实验使用的源仓库元数据 |
| [gitcode_crawl.py](./gitcode_crawl.py) | 搜索公开项目，将仓库和元数据保存到 `CangjieCode/` |
| [parse_func_class.cj](./parse_func_class.cj) | 解析一个 `.cj` 文件并提取函数和类的声明 |

## 解析一个源文件

先加载仓颉 SDK 环境，再从仓库根目录编译解析器。下面以 HumanEval 第 11 题为例，将提取出的函数写入 `build/corpus-example/functions/function_0.cj`。

```bash
mkdir -p build/corpus-example
cjc corpora/code/parse_func_class.cj -o build/parse_func_class
(
  cd build/corpus-example
  ../parse_func_class --input ../../datasets/humaneval/cangjie/solutions/11.cj
)
```

## 重建语料库

出于版权限制，仓库未提供处理后的 `functions.jsonl` 和 `classes.jsonl` 文件。在本地重建语料库时，请保留每个源文件所属的仓库名称和相对路径。

1. 根据[实验元数据](./repo_info.json)选择仓库，或运行 [gitcode_crawl.py](./gitcode_crawl.py) 采集源代码。重新检索得到的仓库列表可能与原实验不同。
2. 使用 `--input` 参数逐个传入 `.cj` 文件。解析器将提取的片段按编号写入当前目录下的 `functions/` 和 `classes/`。请为每个输入文件使用独立的工作目录，以免覆盖已有结果。
3. 将函数声明和类声明分别写入 `functions.jsonl` 和 `classes.jsonl`。每行保存一个 JSON 对象，包含以下三个字段。

| 字段 | 含义 |
|:--|:--|
| `code` | 完整的函数或类声明 |
| `source_file` | 原始 `.cj` 文件路径 |
| `repo` | 源仓库名称 |
