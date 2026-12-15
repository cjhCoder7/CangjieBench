<h1 align="center"><img src="assets/logo.png" alt="" width="32"> CangjieBench</h1>

<p align="center">
    <strong><a href="https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.44">Can LLM Coding Assistants Support Emerging Programming Languages? An Empirical Study on Cangjie</a></strong><br>
    Junhang Cheng, Fang Liu, Jia Li, Chengru Wu, Nanxiang Jiang, Li Zhang
</p>

<p align="center">
    <a href="https://conf.researchr.org/details/eseiw-2026/eseiw-2026-esem---technical-track/44/Can-LLM-Coding-Assistants-Support-Emerging-Programming-Languages-An-Empirical-Study-"><img alt="ESEM 2026 Accepted" src="https://img.shields.io/badge/ESEM%202026-Accepted-18794e.svg"></a>
    <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44"><img alt="DOI 10.4230/LIPIcs.ESEM.2026.44" src="https://img.shields.io/badge/DOI-10.4230%2FLIPIcs.ESEM.2026.44-2563eb.svg"></a>
    <a href="https://arxiv.org/abs/2603.14501"><img alt="arXiv 2603.14501" src="https://img.shields.io/badge/arXiv-2603.14501-b31b1b.svg"></a>
</p>

<p align="center">
    <img src="assets/cangjie_challenge.png" alt="Cangjie Challenge" width="50%">
</p>

<p align="center">
    <img alt="Cangjie Lang" src="https://img.shields.io/badge/Cangjie_Lang.-1.0.0-blue">
    <img alt="cjc" src="https://img.shields.io/badge/cjc-v1.0.0-brightgreen">
    <img alt="dataset" src="https://img.shields.io/badge/dataset-open-purple">
    <img alt="License" src="https://img.shields.io/badge/License-MIT-green.svg">
</p>

<p align="center">如果你喜欢我们的项目，欢迎点一个 ⭐ 以示支持！非常感谢 :)</p>

<h4 align="center">
    <a href="./README_zh.md"><strong>🇨🇳 中文</strong></a> &nbsp;|&nbsp; <a href="./README.md"><strong>🌐 English</strong></a>
</h4>

我们的论文已被 **ESEM 2026 Technical Track** 接收。仓库提供论文使用的评测数据、工具和[实验结果](./Results/README_zh.md)。[查看论文引用](#引用)。

我们将 HumanEval 的 164 道函数题和 ClassEval 的 84 道类实现题人工改写为 **248 道仓颉编程题**，评测六个大语言模型根据自然语言描述编写仓颉代码（Text-to-Code）和将 Python 参考解翻译为仓颉代码（Code-to-Code）的能力。实验比较了直接提示、语法约束提示、文档检索、代码检索和智能体五种方法。

在 Text-to-Code 任务中，GPT-5 直接生成代码的首次通过率（Pass@1）为 **4.8%**。在提示词中加入[仓颉语法速查表](./Prompts/syntax_rule.md)后，通过率升至 **50.4%**。GPT-5 在 Codex CLI 中的通过率达到 **66.9%**。

---

## 目录

- [快速开始](#-快速开始)
- [使用 Harbor 进行评测](#-使用-harbor-进行评测)
- [使用与评测](#%EF%B8%8F-使用与评测)
- [维护题目](#维护题目)
- [什么是仓颉？](#-什么是仓颉)
- [引用](#引用)

---

## 🚀 快速开始

| 目标 | 入口 |
|:--|:--|
| 用 Harbor 评测智能体（推荐） | [Harbor 任务集](./CangjieBench-harbor/) · [示例任务](./CangjieBench-harbor/humaneval-0/) |
| 通过 HTTP 评测生成的代码 | [沙箱搭建与 API 文档](./CangjieBench/README_zh.md) |
| 读取数据集 | [HumanEval JSONL](./CangjieBench/HumanEval_Cangjie.jsonl) · [ClassEval JSONL](./CangjieBench/ClassEval_Cangjie.jsonl) |
| 复现提示词和检索实验 | [提示词](./Prompts/README_zh.md) · [代码语料库](./CangjieCodeCorpus/README_zh.md) · [文档语料库](./CangjieDocCorpus/) |
| 查阅实验结果 | [模型输出与指标](./Results/README_zh.md) · [错误标注](./Error_Analysis/README_zh.md) |
| 维护题目 | [源文件说明](#维护题目) · [生成脚本](./tools/build_tasks.py) · [测试](./tests/) |

## ⚓ 使用 Harbor 进行评测

启动 Docker，确保 `uv` 能调用已安装的 `harbor` 命令。在仓库根目录运行以下命令，用参考解验证第一道题。

```bash
uv run harbor run \
  --path ./CangjieBench-harbor/humaneval-0 \
  --agent oracle \
  --env docker \
  --n-concurrent 1 \
  --yes
```

要运行类实现题，将 `--path` 改为 [`./CangjieBench-harbor/classeval-0`](./CangjieBench-harbor/classeval-0/)。每个目录都是一份独立任务。Harbor 使用 `cjhcoder7/cangjiebench:1.0.0` 构建环境，提供初始 `main.cj`，并运行验证脚本计算得分。此流程无需启动 HTTP 沙箱。

## 🛠️ 使用与评测

### 通过沙箱评测自己的模型

按照[沙箱指南](./CangjieBench/README_zh.md)构建或加载镜像，然后启动服务。

```bash
docker run -it -p 127.0.0.1:8080:8080 cangjie-sandbox:1.0
```

数据集每行包含 `id`、`prompt`、`solution` 和 `test`。将 `prompt` 作为模型输入，避免将参考解和测试用例带入模型上下文。用 JSONL 保存生成结果，每行保留原始 `id`，并将模型生成的仓颉源码写入 `solution`。逐条提交到 HTTP 接口时，补充以秒为单位的 `timeout`。

| 数据集 | ID 示例 | POST 接口 | 测试方式 |
|:--|:--|:--|:--|
| HumanEval | `0`（整数） | `/evaluate_humaneval` | 每个函数运行一组测试 |
| ClassEval | `"0"`（字符串） | `/evaluate_classeval` | 每个类依次运行多组测试，每组单独计时 |

<details>
<summary>用 HumanEval 第一题的参考解检查接口</summary>

另开一个终端，在仓库根目录运行以下命令。

```bash
python3 - <<'PY'
import json
from urllib.request import Request, urlopen

with open("CangjieBench/HumanEval_Cangjie.jsonl", encoding="utf-8") as dataset:
    task = json.loads(next(dataset))
payload = {"id": task["id"], "solution": task["solution"], "timeout": 30}
request = Request("http://localhost:8080/evaluate_humaneval",
                  data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"})
with urlopen(request) as response:
    print(json.load(response))
PY
```

</details>

## 维护题目

修改逐题源文件时，请保持题目、参考解和测试使用相同的数字编号。

| 源目录 | 题目 | 参考解 | 测试 |
|:--|:--|:--|:--|
| [HumanEval/Cangjie](./CangjieBench/HumanEval/Cangjie/) | `Prompts/<id>.txt` | `Solutions/<id>.cj` | `Tests/<id>.cj` |
| [ClassEval/Cangjie](./CangjieBench/ClassEval/Cangjie/) | `Prompts/<id>.cj` | `Solutions/<id>.cj` | `Tests/<id>/<group>.cj` |

ClassEval 的测试文件按数字顺序读取，编号可以不连续，最后一组的结果决定 `main_function_passed`。

要统一修改基础镜像、任务说明或验证脚本，请编辑 [Harbor 模板](./tools/harbor/)。在仓库根目录运行以下命令即可检查或生成数据，只需 Python 3.8 及以上版本的标准库。

```bash
# 只读检查 JSONL 和 Harbor 任务是否与源文件一致
python3 tools/build_tasks.py --check

# 修改源文件或模板后，同步更新两种格式
python3 tools/build_tasks.py --write
```

请将生成结果和源文件一起提交。对于多余的任务目录或测试文件，脚本会列出路径并保留文件，供维护者确认。

### 运行测试

[自动化测试](./tests/)使用模拟编译结果，无需 Docker 或仓颉 SDK。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r CangjieBench/requirements.txt
python -m unittest discover -s tests -v
```

仓库根目录的 [requirements.txt](./requirements.txt) 还包含检索实验和 Python 基线所需的依赖。

## 🤔 什么是仓颉？

**仓颉（Cangjie）** 是由 [华为](https://www.huawei.com/) 设计的一种面向全场景智能的新一代编程语言。它具备**原生 AI 支持**、**天然的全场景适配能力**、**高性能**以及**强安全性**等特性，适用于多设备—云协同环境下的应用开发，为开发者提供卓越的编程体验。

| 资源 | 说明 |
|:--|:--|
| [仓颉语言官方网站](https://cangjie-lang.cn) | 文档、教程、社区支持 |
| [仓颉主页（HarmonyOS 开发者）](https://developer.huawei.com/consumer/cn/cangjie) | HarmonyOS 上仓颉应用开发的工具链与学习资源 |
| [仓颉编译器](https://gitcode.com/Cangjie/cangjie_compiler) | 编译器及 `cjdb` 调试工具的源码 |
| [仓颉运行时](https://gitcode.com/Cangjie/cangjie_runtime) | 运行时环境与标准库 |

## 引用

如果你的研究使用了 CangjieBench 的数据、评测工具或实验结果，请引用 [ESEM 2026 正式发表的论文](https://doi.org/10.4230/LIPIcs.ESEM.2026.44)。

```bibtex
@inproceedings{cheng_et_al:LIPIcs.ESEM.2026.44,
  author    = {Cheng, Junhang and Liu, Fang and Li, Jia and Wu, Chengru and
               Jiang, Nanxiang and Zhang, Li},
  title     = {{Can LLM Coding Assistants Support Emerging Programming Languages?
                An Empirical Study on Cangjie}},
  booktitle = {20th International Symposium on Empirical Software Engineering and Measurement (ESEM 2026)},
  series    = {Leibniz International Proceedings in Informatics (LIPIcs)},
  volume    = {394},
  pages     = {44:1--44:21},
  year      = {2026},
  publisher = {Schloss Dagstuhl -- Leibniz-Zentrum f{\"u}r Informatik},
  doi       = {10.4230/LIPIcs.ESEM.2026.44},
  url       = {https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.44}
}
```
