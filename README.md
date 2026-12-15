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

<p align="center">If you like our project, please give it a star ⭐ to show your support! Thank you :)</p>

<h4 align="center">
    <a href="./README_zh.md"><strong>🇨🇳 中文</strong></a> &nbsp;|&nbsp; <a href="./README.md"><strong>🌐 English</strong></a>
</h4>

Our paper was accepted to the **ESEM 2026 Technical Track**. This repository contains the benchmark, evaluation tools and [experimental results](./Results/README.md) for the study. [Cite the paper](#citation).

We adapted **248 tasks** for Cangjie, including 164 functions from HumanEval and 84 classes from ClassEval. We evaluated six language models on both writing Cangjie code from a description (Text-to-Code) and translating a Python solution into Cangjie (Code-to-Code). We compared direct prompting, syntax guidance, retrieval from documentation or code, and agent workflows.

On Text-to-Code, GPT-5 passed **4.8%** of tasks on its first attempt with direct prompting. Adding a [Cangjie syntax reference](./Prompts/syntax_rule.md) raised Pass@1 to **50.4%**. GPT-5 with Codex CLI reached **66.9%**.

---

## Table of Contents

- [Quickstart](#-quickstart)
- [Evaluate with Harbor](#-evaluate-with-harbor)
- [Usage & Evaluation](#%EF%B8%8F-usage--evaluation)
- [Maintaining tasks](#maintaining-tasks)
- [What is Cangjie?](#-what-is-cangjie)
- [Citation](#citation)

---

## 🚀 Quickstart

| Goal | Start here |
|:--|:--|
| Run an agent with Harbor (recommended) | [Harbor tasks](./CangjieBench-harbor/) · [Example task](./CangjieBench-harbor/humaneval-0/) |
| Evaluate generated code over HTTP | [Sandbox setup and API](./CangjieBench/README.md) |
| Read the datasets | [HumanEval JSONL](./CangjieBench/HumanEval_Cangjie.jsonl) · [ClassEval JSONL](./CangjieBench/ClassEval_Cangjie.jsonl) |
| Reproduce prompting and retrieval | [Prompts](./Prompts/README.md) · [Code corpus](./CangjieCodeCorpus/README.md) · [Documentation corpus](./CangjieDocCorpus/) |
| Inspect the experiments | [Model outputs and metrics](./Results/README.md) · [Failure labels](./Error_Analysis/README.md) |
| Maintain tasks | [Source files](#maintaining-tasks) · [Generator](./tools/build_tasks.py) · [Tests](./tests/) |

## ⚓ Evaluate with Harbor

With Docker running and the `harbor` CLI available to `uv`, run the reference solution from the repository root.

```bash
uv run harbor run \
  --path ./CangjieBench-harbor/humaneval-0 \
  --agent oracle \
  --env docker \
  --n-concurrent 1 \
  --yes
```

To try a class task, change `--path` to [`./CangjieBench-harbor/classeval-0`](./CangjieBench-harbor/classeval-0/). Each directory contains a standalone task. Harbor builds its environment from `cjhcoder7/cangjiebench:1.0.0`, gives the agent a starter `main.cj` and runs the verifier to produce a reward. This workflow runs independently of the HTTP sandbox.

## 🛠️ Usage & Evaluation

### Evaluate a model through the sandbox

Follow the [sandbox guide](./CangjieBench/README.md) to build or load the image, then start the server.

```bash
docker run -it -p 127.0.0.1:8080:8080 cangjie-sandbox:1.0
```

Each dataset row contains `id`, `prompt`, `solution` and `test`. Use `prompt` as the model input and keep the reference solution and tests out of the model context. Save one JSON object per generation with the original `id` and the generated Cangjie code in `solution`. Add `timeout` in seconds when submitting each object via HTTP.

| Dataset | ID example | POST endpoint | Test layout |
|:--|:--|:--|:--|
| HumanEval | `0` (integer) | `/evaluate_humaneval` | One test program per function |
| ClassEval | `"0"` (string) | `/evaluate_classeval` | A list of test programs with a separate timeout for each |

<details>
<summary>Check the API with the first HumanEval reference solution</summary>

Run this in a second terminal from the repository root.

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

## Maintaining tasks

Edit the per-task files using the same numeric ID for the prompt, solution and tests.

| Source directory | Prompt | Reference solution | Tests |
|:--|:--|:--|:--|
| [HumanEval/Cangjie](./CangjieBench/HumanEval/Cangjie/) | `Prompts/<id>.txt` | `Solutions/<id>.cj` | `Tests/<id>.cj` |
| [ClassEval/Cangjie](./CangjieBench/ClassEval/Cangjie/) | `Prompts/<id>.cj` | `Solutions/<id>.cj` | `Tests/<id>/<group>.cj` |

ClassEval test filenames are sorted numerically and can have gaps. The last group determines `main_function_passed`.

Edit [Harbor templates](./tools/harbor/) for shared changes such as the base image, instructions or verifier. Run these commands at the repository root with Python 3.8+ and the standard library.

```bash
# Check the distributed JSONL and Harbor files without making changes
python3 tools/build_tasks.py --check

# Regenerate both formats after editing the sources or templates
python3 tools/build_tasks.py --write
```

Commit generated changes with their sources. The generator reports obsolete task directories and extra tests for manual review and leaves them in place.

### Run the tests

The [tests](./tests/) use a simulated compiler. They run without Docker or the Cangjie SDK.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r CangjieBench/requirements.txt
python -m unittest discover -s tests -v
```

The root [requirements.txt](./requirements.txt) also includes research dependencies for retrieval and Python baselines.

## 🤔 What is Cangjie?

**Cangjie** (designed by [Huawei](https://www.huawei.com/en/)) is a next-generation programming language designed for all-scenario intelligence. It features native AI support, innate all-scenario versatility, high performance, and robust security. Cangjie is suitable for application development across diverse device-cloud environments, providing developers with an exceptional programming experience.

| Resource | Description |
|:--|:--|
| [Cangjie Official Website](https://cangjie-lang.cn/en) | Documentation, tutorials, and community support |
| [Cangjie Homepage (HarmonyOS)](https://developer.huawei.com/consumer/cn/cangjie) | Toolchains and learning resources for HarmonyOS development |
| [Cangjie Compiler](https://gitcode.com/Cangjie/cangjie_compiler) | Source code for the compiler and `cjdb` debugging tool |
| [Cangjie Runtime](https://gitcode.com/Cangjie/cangjie_runtime) | Runtime environment and standard library |

## Citation

If you use the CangjieBench tasks, evaluation tools or results in your research, please cite our [ESEM 2026 paper](https://doi.org/10.4230/LIPIcs.ESEM.2026.44).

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
