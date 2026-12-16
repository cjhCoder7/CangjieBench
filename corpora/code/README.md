# Cangjie code corpus

[← Home](../../README.md) · [中文](./README_zh.md) · [Prompts](../../prompts/README.md) · [Repositories](./repo_info.json)

The code retrieval experiments used **30,341 functions** and **31,483 class definitions** collected through November 10, 2025. We selected open-source repositories in which Cangjie accounted for at least 80% of the code. We extracted function and class declarations using Cangjie's abstract syntax tree (AST) tools.

We included projects regardless of SDK or compiler version. Some retrieved examples may therefore use syntax that differs from the version used for evaluation.

## Files in this directory

| File | Purpose |
|:--|:--|
| [repo_info.json](./repo_info.json) | Source repository metadata from the study |
| [gitcode_crawl.py](./gitcode_crawl.py) | Search public projects and save repositories and metadata under `CangjieCode/` |
| [parse_func_class.cj](./parse_func_class.cj) | Extract function and class declarations from one `.cj` file |

## Parse a source file

Activate the Cangjie SDK and compile the parser from the repository root. This example extracts the function from HumanEval 11 into `build/corpus-example/functions/function_0.cj`.

```bash
mkdir -p build/corpus-example
cjc corpora/code/parse_func_class.cj -o build/parse_func_class
(
  cd build/corpus-example
  ../parse_func_class --input ../../datasets/humaneval/cangjie/solutions/11.cj
)
```

## Reconstructing the corpus

For copyright reasons, this repository omits the processed `functions.jsonl` and `classes.jsonl` files. When rebuilding them locally, preserve each source file's repository name and relative path.

1. Select repositories from the [study metadata](./repo_info.json) or run [gitcode_crawl.py](./gitcode_crawl.py) to collect source code. A new search may return a different set of repositories.
2. Run the parser with `--input` for each `.cj` file. It writes numbered snippets to `functions/` and `classes/` in the current directory. Use a separate working directory for each input file to avoid overwriting earlier results.
3. Collect the function and class declarations in `functions.jsonl` and `classes.jsonl`, respectively. Each line contains one JSON object with the following fields.

| Field | Contents |
|:--|:--|
| `code` | Complete function or class declaration |
| `source_file` | Original `.cj` file path |
| `repo` | Source repository name |
