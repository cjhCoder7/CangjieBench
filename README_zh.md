<p align="center">
    <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cangjiebench-dark.webp">
        <img src="./assets/cangjiebench.webp" alt="CangjieBench" width="100%">
    </picture>
</p>

<p align="center">
    <strong>面向大语言模型的仓颉代码生成与翻译基准</strong>
</p>

<p align="center">
    <a href="https://conf.researchr.org/details/eseiw-2026/eseiw-2026-esem---technical-track/44/Can-LLM-Coding-Assistants-Support-Emerging-Programming-Languages-An-Empirical-Study-"><img alt="ESEM 2026 Accepted" src="https://img.shields.io/badge/ESEM%202026-Accepted-087565.svg?labelColor=20394d"></a>
    <a href="https://arxiv.org/abs/2603.14501"><img alt="arXiv 2603.14501" src="https://img.shields.io/badge/arXiv-2603.14501-ac4026.svg?labelColor=20394d"></a>
    <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44"><img alt="DOI 10.4230/LIPIcs.ESEM.2026.44" src="https://img.shields.io/badge/DOI-10.4230%2FLIPIcs.ESEM.2026.44-235a90.svg?labelColor=20394d"></a>
    <a href="./docs/docker_zh.md"><img alt="Docker 2.1.0" src="https://img.shields.io/badge/Docker-2.1.0-086DD7?logo=docker&amp;logoColor=white&amp;labelColor=20394d"></a>
    <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-4a687a.svg?labelColor=20394d"></a>
</p>

<p align="center">
    <a href="./README.md">English</a> · <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44">论文</a> · <a href="#实验结果">结果</a> · <a href="#快速开始">快速开始</a> · <a href="#数据与提示词">数据</a> · <a href="./docs/docker_zh.md">Docker</a> · <a href="./docs/evaluation_zh.md">评测</a> · <a href="#仓库结构">目录</a> · <a href="#引用">引用</a>
</p>

## 实验结果

CangjieBench 包含 164 道函数题和 84 道类实现题。每道题有两种输入方式。模型可以根据题目描述直接编写仓颉代码，也可以将 Python 参考解翻译为仓颉代码。

在使用仓颉 1.0.0 的论文实验中，GPT-5 仅凭题目描述解出 **12 道**。在提示词中加入[仓颉语法速查表](./prompts/shared/syntax_rule.md)后，解题数增至 **125 道**。

<p align="center">
    <img src="./assets/figures/tasks_zh.svg" width="820" alt="GPT-5 在 248 道文本生成代码任务上的首次通过率。直接提示 4.8%，文档检索 26.2%，代码检索 33.9%，语法约束 50.4%，Codex CLI 66.9%。">
</p>

<p align="center">
    每个标记代表一道题，各组按题号排列。使用 Codex CLI 时，GPT-5 解出 <strong>166 道题</strong>。<br>
    ClassEval 中有 57 份提交编译成功，其中 27 份通过全部测试，另 30 份以橙色圆环标出。
</p>

<p align="center">
    <a href="./results/README_zh.md">六个模型的结果</a> · <a href="./results/error_analysis/README_zh.md">失败原因分析</a> · <a href="./prompts/README_zh.md">提示词模板</a>
</p>

## 快速开始

两个镜像均适用于 **Linux x86-64**，内置 11 个仓颉 SDK 和配套的 stdx。按需拉取其中一个即可。

| 目标 | Docker Hub 镜像 | 所需工具 |
|:--|:--|:--|
| [提交仓颉代码](#http-沙箱) | [`cjhcoder7/cangjie-sandbox:2.1.0`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Docker、curl |
| [评测编程智能体](#harbor) | [`cjhcoder7/cangjiebench:2.1.0`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Docker Compose、Python 3.8+、uv |

### HTTP 沙箱

启动本地服务，无需克隆仓库。

```bash
docker pull cjhcoder7/cangjie-sandbox:2.1.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.1.0
```

服务就绪后，查看可用版本，再用 SDK 1.2.1 运行第一个程序。

```bash
curl -fsS http://127.0.0.1:8080/versions
curl -i http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{"sdk_version":"1.2.1","solution":"main() { println(42) }","timeout":30}'
```

服务应返回 `"failure_kind": "passed"` 和 `"output": "42\n"`。要评测函数或类，请保持服务运行，按下方示例提交整数题号和仓颉源码。评测结束后运行 `docker stop cangjie-sandbox`。

[评测本地文件](./docs/evaluation_zh.md#评测本地文件) · [验证参考答案](./docs/evaluation_zh.md#用参考答案验证两个数据集) · [接口说明](./docs/evaluation_zh.md#接口说明) · [切换 SDK](./docs/docker_zh.md#切换仓颉版本)

### Harbor

[HumanEval 11](./datasets/humaneval/cangjie/prompts/11.txt) 要求对两个二进制字符串逐位异或。例如，`string_xor("010", "110")` 应返回 `"100"`。

在仓库根目录执行下方命令，使用镜像 `2.1.0` 和 SDK `1.2.1`。直接运行顶层 `tasks/` 下的任务会使用原版镜像 `1.0.0`。

```bash
docker pull cjhcoder7/cangjiebench:2.1.0
docker tag cjhcoder7/cangjiebench:2.1.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

`oracle` 使用仓库中的参考解，无需模型密钥。通过后，Harbor 显示 **Reward 1.0**。将路径末尾的 `humaneval-11` 换成 `classeval-48` 即可验证类实现题。

> **复现实验**　两个镜像的 `latest` 均指向 `2.1.0`。HTTP 默认使用 SDK `1.0.0`。请记录镜像摘要、SDK 版本和仓库提交号。参见[版本与警告报告](./results/sdk_compatibility/alignment.md)。

<details>
<summary>使用原始 Harbor 镜像 1.0.0</summary>

仓库根目录 [`tasks/`](./tasks/) 里的 248 道题使用 `cjhcoder7/cangjiebench:1.0.0`。要复现论文分数，还需使用当时的题库和评分脚本。

```bash
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path tasks/humaneval-11 \
  --agent oracle --env docker --n-concurrent 1 --yes
```

</details>

## 数据与提示词

| 数据集 | 题量 | 示例 |
|:--|:--|:--|
| [HumanEval](./datasets/HumanEval_Cangjie.jsonl) | 164 | [`11` · 字符串异或](./tasks/humaneval-11/) |
| [ClassEval](./datasets/ClassEval_Cangjie.jsonl) | 84 | [`0` · 访问过滤器](./tasks/classeval-0/) |

每条 JSONL 记录包含 `id`、`prompt`、`solution` 和 `test` 四个字段。两个数据集的 `id` 都是整数。跨数据集查找时，同时使用数据集名和题号。仓颉参考解和测试用例仅用于评测，不应写入提示词。

- **文本生成代码（Text-to-Code）** 使用 `prompt` 中的题目描述。
- **代码翻译（Code-to-Code）** 在题目描述之外，还需提供 [HumanEval](./datasets/humaneval/python/solutions/) 或 [ClassEval](./datasets/classeval/python/solutions/) 中同一编号的 Python 参考解。

[数据格式](./datasets/README_zh.md) · [全部 Harbor 任务](./tasks/) · [评测流程图](./assets/benchmark.png) · [代码语料库](./corpora/code/README_zh.md) · [语言手册](./corpora/documentation/manual/source_zh_cn/) · [标准库文档](./corpora/documentation/libs/std/)

## 仓库结构

| 目录 | 内容 |
|:--|:--|
| [`datasets/`](./datasets/README_zh.md) | 两套数据集的题目、参考解、测试和 JSONL 文件 |
| [`tasks/`](./tasks/) | 使用原版镜像 `1.0.0` 的 248 个 Harbor 任务。[指定 SDK](./docs/evaluation_zh.md#harbor) 时，任务生成在 `build/harbor/<SDK>/tasks/` |
| [`sandbox/`](./sandbox/) · [`docker/`](./docker/) | HTTP 服务、判分程序、镜像构建文件和 SDK 配置 |
| [`prompts/`](./prompts/README_zh.md) · [`corpora/`](./corpora/) | 生成和翻译模板、语法速查表、检索语料 |
| [`results/`](./results/README_zh.md) | 模型输出、评测记录、错误标注和 SDK 兼容性报告 |
| [`tools/`](./tools/) · [`tests/`](./tests/) | 任务生成、镜像构建、批量评测、绘图和回归测试 |
| [`docs/`](./docs/) | [Docker 使用指南](./docs/docker_zh.md) · [评测指南](./docs/evaluation_zh.md) |

多版本任务和本地编译产物保存在 `build/`，不随仓库提交。

<details>
<summary>旧版脚本的路径对照表</summary>

对照[迁移前的仓库](https://github.com/cjhCoder7/CangjieBench/tree/412d4a5c00d6a1ab9af348b914bfa0ccc111ab9c)更新脚本。以下路径均相对于仓库根目录。

| 原路径 | 现路径 |
|:--|:--|
| `CangjieBench-harbor/` | [`tasks/`](./tasks/) |
| `build/harbor/<SDK>/CangjieBench-harbor/` | `build/harbor/<SDK>/tasks/` |
| `CangjieBench/*_Cangjie.jsonl` | `datasets/*_Cangjie.jsonl` |
| `CangjieBench/HumanEval/Cangjie/Prompts/` | [`datasets/humaneval/cangjie/prompts/`](./datasets/humaneval/cangjie/prompts/) |
| `CangjieBench/ClassEval/Python/Solutions/` | [`datasets/classeval/python/solutions/`](./datasets/classeval/python/solutions/) |
| `CangjieBench/README_zh.md` | [`docs/docker_zh.md`](./docs/docker_zh.md) · [`docs/evaluation_zh.md`](./docs/evaluation_zh.md) |
| `CangjieBench/app.py` | [`sandbox/app.py`](./sandbox/app.py) |
| `CangjieBench/Dockerfile` | [`docker/legacy/Dockerfile`](./docker/legacy/Dockerfile) |
| `CangjieBench/Dockerfile.multi` | [`docker/Dockerfile`](./docker/Dockerfile) |
| `CangjieBench/docker/sdks.json` | [`docker/sdk/versions.json`](./docker/sdk/versions.json) |
| `CangjieBench/stdx/sha256.json` | [`docker/stdx/versions.json`](./docker/stdx/versions.json) |
| `Prompts/prompt_direct.md` | [`prompts/generation/prompt_direct.md`](./prompts/generation/prompt_direct.md) |
| `Prompts/prompt_direct_trans.md` | [`prompts/translation/prompt_direct_trans.md`](./prompts/translation/prompt_direct_trans.md) |
| `Prompts/syntax_rule.md` | [`prompts/shared/syntax_rule.md`](./prompts/shared/syntax_rule.md) |
| `CangjieCodeCorpus/` | [`corpora/code/`](./corpora/code/) |
| `CangjieDocCorpus/` | [`corpora/documentation/`](./corpora/documentation/) |
| `Results/Text_to_Code/Direct/` | [`results/text_to_code/direct/`](./results/text_to_code/direct/) |
| `Results/Code_to_Code/RAG(Doc)/` | [`results/code_to_code/rag_doc/`](./results/code_to_code/rag_doc/) |
| `Results/Python/Direct/` | [`results/python/direct/`](./results/python/direct/) |
| `Results/Pass10/` | [`results/pass_at_10/`](./results/pass_at_10/) |
| `Error_Analysis/` | [`results/error_analysis/`](./results/error_analysis/) |

更新脚本后，在仓库根目录运行 `python3 tools/build_tasks.py --check`。如需切换 SDK，请按[评测指南](./docs/evaluation_zh.md#harbor)重新生成对应任务。

</details>

## 维护题目

在 [`datasets/`](./datasets/README_zh.md#修改题目) 修改题目、参考解或测试。公共任务说明和验证脚本放在 [`tools/harbor/`](./tools/harbor/)。从仓库根目录执行以下命令，生成器只依赖 Python 3.8 及以上版本的标准库。

```bash
python3 tools/build_tasks.py --write
python3 tools/build_tasks.py --check
```

`--write` 会更新两份 JSONL 和顶层 `tasks/`。只想核对文件时，单独运行 `--check` 即可。更新实验记录后，运行 `python3 tools/render_figures.py` 重新生成中英文图表。

<details>
<summary>运行离线测试</summary>

[测试套件](./tests/)可在没有 Docker 的环境中运行。若未找到 `cjc`，需要仓颉编译器的测试会自动跳过。根目录的 [requirements.txt](./requirements.txt) 还列出了检索实验和 Python 基线实验所需的依赖。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r sandbox/requirements.txt
python -m unittest discover -s tests -v
```

</details>

## 仓颉语言与项目许可

仓颉是华为开发的通用编程语言。评测代码采用 [MIT 许可证](./LICENSE)。

[研究动机图](./assets/cangjie_challenge.png) · [仓颉官网](https://cangjie-lang.cn) · [HarmonyOS 开发](https://developer.huawei.com/consumer/cn/cangjie) · [编译器](https://gitcode.com/Cangjie/cangjie_compiler) · [运行时](https://gitcode.com/Cangjie/cangjie_runtime)

## 引用

<strong><a href="https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.44">Can LLM Coding Assistants Support Emerging Programming Languages? An Empirical Study on Cangjie</a></strong><br>
Junhang Cheng, Fang Liu, Jia Li, Chengru Wu, Nanxiang Jiang, Li Zhang<br>
<em>ESEM 2026 · Technical Track</em> · [DOI](https://doi.org/10.4230/LIPIcs.ESEM.2026.44) · [arXiv](https://arxiv.org/abs/2603.14501) · [CITATION.cff](./CITATION.cff)

```bibtex
@inproceedings{cheng_et_al:LIPIcs.ESEM.2026.44,
  author    = {Cheng, Junhang and Liu, Fang and Li, Jia and Wu, Chengru and
               Jiang, Nanxiang and Zhang, Li},
  title     = {{Can LLM Coding Assistants Support Emerging Programming Languages?
                An Empirical Study on Cangjie}},
  booktitle = {20th International Symposium on Empirical Software Engineering
               and Measurement (ESEM 2026)},
  series    = {Leibniz International Proceedings in Informatics (LIPIcs)},
  volume    = {394},
  pages     = {44:1--44:21},
  year      = {2026},
  publisher = {Schloss Dagstuhl -- Leibniz-Zentrum f{\"u}r Informatik},
  doi       = {10.4230/LIPIcs.ESEM.2026.44},
  url       = {https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.44}
}
```
