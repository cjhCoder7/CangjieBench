# Cangjie code corpus

[CangjieBench](../README.md) · [简体中文](./README_zh.md) · [Code retrieval prompts](../Prompts/README.md) · [Source repositories](./repo_info.json)

The code retrieval experiments used **30,341 functions** and **31,483 class definitions** collected through November 10, 2025. We selected open-source repositories with at least 80% Cangjie code and extracted declarations with Cangjie's abstract syntax tree (AST) tools.

We included multiple SDK and compiler versions to cover more public projects. Retrieved snippets may use syntax from a different version than the evaluation environment.

## Files in this directory

| File | Purpose |
|:--|:--|
| [repo_info.json](./repo_info.json) | Source repository metadata from the study |
| [gitcode_crawl.py](./gitcode_crawl.py) | Search public projects and save repositories and metadata under `CangjieCode/` |
| [parse_func_class.cj](./parse_func_class.cj) | Extract function and class declarations from one `.cj` file |
| [parse_func_class](./parse_func_class) | Compiled parser for Linux x86-64 |

## From source files to retrieval records

Copyright restrictions prevent us from distributing the processed `functions.jsonl` and `classes.jsonl` files. To reconstruct a local corpus, track the repository and path of each input file.

1. Collect code with [gitcode_crawl.py](./gitcode_crawl.py) or select projects from the [metadata](./repo_info.json). A new search may return different repositories.
2. Pass each `.cj` file to the parser with `--input`. It writes numbered snippets to `functions/` and `classes/` in the current directory. Use a separate working directory for each input to avoid filename collisions.
3. Assemble the snippets into the two JSONL files. Each line contains the following fields.

| Field | Contents |
|:--|:--|
| `code` | Complete function or class declaration |
| `source_file` | Original `.cj` file path |
| `repo` | Source repository name |
