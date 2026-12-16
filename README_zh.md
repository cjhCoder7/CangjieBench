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
    <a href="./docs/docker_zh.md"><img alt="Docker 镜像" src="https://img.shields.io/badge/-Docker-086DD7?logo=docker&amp;logoColor=white&amp;labelColor=20394d"></a>
    <a href="./LICENSE"><img alt="MIT 许可证" src="https://img.shields.io/badge/MIT-4a687a.svg"></a>
</p>

<p align="center">
    <a href="./README.md">English</a> · <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44">论文</a> · <a href="#实验结果">结果</a> · <a href="#快速开始">快速开始</a> · <a href="#数据与提示词">数据</a> · <a href="#引用">引用</a>
</p>

## 实验结果

CangjieBench 收录了 164 道函数题和 84 道类实现题。代码生成任务要求模型根据题目描述，用仓颉实现对应的函数或类。代码翻译任务还提供同一题目的 Python 参考解，要求模型将其翻译成仓颉代码。

论文实验使用仓颉 SDK `1.0.0`。GPT-5 仅凭题目描述解出 **12 道题**，加入[仓颉语法速查表](./prompts/shared/syntax_rule.md)后解出 **125 道**。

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

用 [HTTP 沙箱](#http-沙箱)评测已有代码，或用 [Harbor](#harbor) 评测编程智能体。两种方式均使用 [Docker Hub 镜像](./docs/docker_zh.md)（Linux x86-64）和仓颉 SDK `1.2.1`。

### HTTP 沙箱

只需 Docker 和 curl，无需克隆仓库。先启动沙箱。

```bash
docker run --pull=always --rm -d \
  --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 \
  -e CANGJIE_VERSION=1.2.1 \
  cjhcoder7/cangjie-sandbox:latest
```

运行一个输出 `42` 的程序。

```bash
url=http://127.0.0.1:8080
curl -fsS "$url/run_code" \
  --retry 5 --retry-connrefused \
  -H 'Content-Type: application/json' \
  -d '{
    "solution": "main() { println(42) }",
    "timeout": 30
  }'
```

响应中的 `output` 应为 `"42\n"`。要[评测本地文件](./docs/evaluation_zh.md#评测本地文件)，请保持服务运行。使用完毕后执行 `docker stop cangjie-sandbox`。

[验证参考解](./docs/evaluation_zh.md#用参考答案验证两个数据集) · [切换 SDK](./docs/docker_zh.md#切换仓颉版本) · [接口说明](./docs/evaluation_zh.md#接口说明)

### Harbor

仓库已包含 [248 个可直接运行的任务](./tasks/)。安装 Docker Compose 和 uv 后，在仓库根目录运行 [HumanEval 第 11 题](./datasets/humaneval/cangjie/prompts/11.txt)。

```bash
docker pull cjhcoder7/cangjiebench:latest
uv run --python 3.12 --with harbor==0.28.0 \
  harbor run --path tasks/humaneval-11 \
  --agent oracle --env docker --yes
```

`oracle` 运行参考解，无需模型密钥，预期得分为 **1.0**。将 `humaneval-11` 换成 `classeval-48` 可验证类实现题。

[评测指南](./docs/evaluation_zh.md) · [指定 SDK](./docs/evaluation_zh.md#harbor) · [验证报告](./results/sdk_compatibility/alignment.md)

## 数据与提示词

| 数据集 | 题量 | 示例 |
|:--|:--|:--|
| [HumanEval](./datasets/HumanEval_Cangjie.jsonl) | 164 | [`11` · 字符串异或](./tasks/humaneval-11/) |
| [ClassEval](./datasets/ClassEval_Cangjie.jsonl) | 84 | [`48` · IP 地址校验](./tasks/classeval-48/) |

每条 JSONL 记录包含 `id`、`prompt`、`solution` 和 `test` 四个字段。两个数据集的 `id` 都是整数。跨数据集查找时，同时使用数据集名和题号。仓颉参考解和测试用例仅用于评测，不应写入提示词。

- **文本生成代码（Text-to-Code）** 使用 `prompt` 中的题目描述。
- **代码翻译（Code-to-Code）** 在题目描述之外，还需提供 [HumanEval](./datasets/humaneval/python/solutions/) 或 [ClassEval](./datasets/classeval/python/solutions/) 中同一编号的 Python 参考解。

**数据与任务**　[数据格式](./datasets/README_zh.md) · [全部任务](./tasks/) · [评测流程](./assets/benchmark.png)<br>
**检索语料**　[代码语料库](./corpora/code/README_zh.md) · [语言手册](./corpora/documentation/manual/source_zh_cn/) · [标准库](./corpora/documentation/libs/std/)

## 仓库结构

| 目录 | 内容 |
|:--|:--|
| [`datasets/`](./datasets/README_zh.md) | 两套数据集的题目、参考解、测试和 JSONL 文件 |
| [`tasks/`](./tasks/) | 248 个可直接运行的 Harbor 任务 |
| [`sandbox/`](./sandbox/) · [`docker/`](./docker/) | HTTP 服务、判分程序、镜像构建文件和 SDK 配置 |
| [`prompts/`](./prompts/README_zh.md) · [`corpora/`](./corpora/) | 生成和翻译模板、语法速查表、检索语料 |
| [`results/`](./results/README_zh.md) | 模型输出、评测记录、错误标注和 SDK 兼容性报告 |
| [`tools/`](./tools/) · [`tests/`](./tests/) | 任务生成、镜像构建、批量评测、绘图和回归测试 |
| [`docs/`](./docs/) | [Docker 使用指南](./docs/docker_zh.md) · [评测指南](./docs/evaluation_zh.md) |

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
