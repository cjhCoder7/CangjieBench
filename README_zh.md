<h1 align="center">
    <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cangjiebench-dark.webp">
        <img src="./assets/cangjiebench.webp" alt="CangjieBench" width="100%">
    </picture>
</h1>

<p align="center">
    <strong><a href="https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.44">Can LLM Coding Assistants Support Emerging Programming Languages? An Empirical Study on Cangjie</a></strong><br>
    Junhang Cheng, Fang Liu, Jia Li, Chengru Wu, Nanxiang Jiang, Li Zhang
</p>

<p align="center">
    <a href="https://conf.researchr.org/details/eseiw-2026/eseiw-2026-esem---technical-track/44/Can-LLM-Coding-Assistants-Support-Emerging-Programming-Languages-An-Empirical-Study-"><img alt="ESEM 2026 Accepted" src="https://img.shields.io/badge/ESEM%202026-Accepted-18794e.svg"></a>
    <a href="https://arxiv.org/abs/2603.14501"><img alt="arXiv 2603.14501" src="https://img.shields.io/badge/arXiv-2603.14501-b31b1b.svg"></a>
    <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44"><img alt="DOI 10.4230/LIPIcs.ESEM.2026.44" src="https://img.shields.io/badge/DOI-10.4230%2FLIPIcs.ESEM.2026.44-2563eb.svg"></a>
    <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-42617b.svg"></a>
</p>

<p align="center">
    <a href="./README.md">English</a> · <a href="#快速开始">快速开始</a> · <a href="#实验结果">结果</a> · <a href="#数据与提示词">数据</a> · <a href="#引用">引用</a>
</p>

**CangjieBench** 用 **248 道题**评测大语言模型编写仓颉代码的能力。模型需要根据题目描述生成代码，或将 Python 解答翻译为仓颉代码。我们的论文已被 **ESEM 2026 Technical Track** 接收。

## 快速开始

用 [HumanEval 第 11 题](./CangjieBench-harbor/humaneval-11/) 验证环境。这道题要求对两个二进制字符串逐位异或，例如输入 `010` 和 `110`，应返回 `100`。启动 Docker，确保 `uv` 能调用已安装的 Harbor，然后在仓库根目录运行以下命令。

```bash
task=CangjieBench-harbor/humaneval-11
uv run harbor run --path "$task" \
  --agent oracle --env docker \
  --n-concurrent 1 --yes
```

`oracle` 会把[参考解](./CangjieBench-harbor/humaneval-11/solution/solve.sh)写入 `main.cj`。Harbor 在 `cjhcoder7/cangjiebench:1.0.0` 镜像中编译代码并运行[测试](./CangjieBench-harbor/humaneval-11/tests/test_cases.cj)。全部通过时，预期得分为 **1**。试跑类实现题时，将 `humaneval-11` 换成 [`classeval-0`](./CangjieBench-harbor/classeval-0/)。

已有模型生成的代码？可以直接用 [HTTP 沙箱](#http-沙箱)提交评测。

## 实验结果

**一份语法速查表能带来多大提升？** 在文本生成代码（Text-to-Code）实验中，给提示词加上[仓颉语法速查表](./Prompts/syntax_rule.md)后，六个模型的首次通过率（Pass@1）均有提升。GPT-5 一次就能通过的题目从 **12 道增至 125 道**。

<p align="center">
    <img src="./assets/figures/syntax_zh.svg" width="720" alt="六个模型的 Text-to-Code 首次通过率。GPT-5 从 4.8% 提高到 50.4%，Kimi-K2 从 15.3% 提高到 40.7%。">
</p>

只有编译成功且通过全部测试，才算解出一道题。在 Codex CLI 中，GPT-5 可以根据编译反馈修改代码，最终通过 248 道题中的 166 道（**66.9%**）。

[全部模型与五种方法](./Results/README_zh.md) · [失败原因分析](./Error_Analysis/README_zh.md) · [实验提示词](./Prompts/README_zh.md)

## 数据与提示词

| 数据集 | 题目 | ID 示例 | 可直接运行的任务 |
|:--|:--|:--|:--|
| [HumanEval](./CangjieBench/HumanEval_Cangjie.jsonl) | 164 道函数题 | `11`（整数） | [字符串异或](./CangjieBench-harbor/humaneval-11/) |
| [ClassEval](./CangjieBench/ClassEval_Cangjie.jsonl) | 84 道类实现题 | `"0"`（字符串） | [访问过滤器](./CangjieBench-harbor/classeval-0/) |

每行 JSONL 包含 `id`、`prompt`、`solution` 和 `test`。生成时只向模型提供 `prompt`。做代码翻译（Code-to-Code）实验时，再加入相同 ID 的 Python 参考解。仓颉参考解和测试用例留给评测阶段使用。

- **复现生成实验**　[提示词模板](./Prompts/README_zh.md) · [HumanEval 的 Python 解答](./CangjieBench/HumanEval/Python/Solutions/) · [ClassEval 的 Python 解答](./CangjieBench/ClassEval/Python/Solutions/)
- **构建检索语料**　[代码语料库](./CangjieCodeCorpus/README_zh.md) · [语言手册](./CangjieDocCorpus/manual/source_zh_cn/) · [标准库文档](./CangjieDocCorpus/libs/std/)
- **查看任务设计**　[数据构建与评测流程图](./assets/benchmark.png) · [Harbor 任务全集](./CangjieBench-harbor/)

## HTTP 沙箱

按[沙箱指南](./CangjieBench/README_zh.md)构建或加载镜像。沙箱与 Harbor 可以独立使用。

```bash
docker run -it -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:1.0
```

向 `/evaluate_humaneval` 或 `/evaluate_classeval` 逐题提交原始 `id`、模型生成的 `solution` 和以秒为单位的 `timeout`。ClassEval 的每组测试单独计时，所有组均通过才算整题通过。

<details>
<summary>用第一道 HumanEval 题的参考解验证 API</summary>

另开一个终端，在仓库根目录运行以下命令。响应中的 `passed` 应为 `true`。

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

<details>
<summary>修改源文件，重新生成 JSONL 和 Harbor 任务</summary>

同一题的题目、参考解和测试使用相同的数字编号。ClassEval 的测试组按文件名中的数字排序，编号可以不连续。最后一组决定 `main_function_passed`。

| 源目录 | 题目 | 参考解 | 测试 |
|:--|:--|:--|:--|
| [HumanEval/Cangjie](./CangjieBench/HumanEval/Cangjie/) | `Prompts/<id>.txt` | `Solutions/<id>.cj` | `Tests/<id>.cj` |
| [ClassEval/Cangjie](./CangjieBench/ClassEval/Cangjie/) | `Prompts/<id>.cj` | `Solutions/<id>.cj` | `Tests/<id>/<group>.cj` |

修改[共享模板](./tools/harbor/)即可统一更新镜像、任务说明和验证脚本。在仓库根目录使用 Python 3.8 或以上版本运行以下命令，只需标准库。

```bash
# 只读检查 JSONL 和 Harbor 任务是否与源文件一致
python3 tools/build_tasks.py --check

# 修改源文件或模板后，同步更新两种格式
python3 tools/build_tasks.py --write
```

脚本会列出多余的任务目录或测试文件，供维护者确认。请将生成结果和源文件一起提交。修改实验汇总后，运行 `python3 tools/render_figures.py` 更新中英文图表。

</details>

<details>
<summary>运行离线测试</summary>

[自动化测试](./tests/)使用模拟编译结果，无需 Docker 或仓颉 SDK。根目录的 [requirements.txt](./requirements.txt) 另含检索实验和 Python 基线的依赖。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r CangjieBench/requirements.txt
python -m unittest discover -s tests -v
```

</details>

## 仓颉语言与项目许可

仓颉是华为设计的通用编程语言。本项目使用仓颉和 `cjc` 1.0.0，代码采用 [MIT 许可](./LICENSE)。

[研究动机图](./assets/cangjie_challenge.png) · [仓颉官网](https://cangjie-lang.cn) · [HarmonyOS 开发](https://developer.huawei.com/consumer/cn/cangjie) · [编译器](https://gitcode.com/Cangjie/cangjie_compiler) · [运行时](https://gitcode.com/Cangjie/cangjie_runtime)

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
