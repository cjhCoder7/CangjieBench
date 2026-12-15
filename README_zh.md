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
    <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-4a687a.svg?labelColor=20394d"></a>
</p>

<p align="center">
    <a href="./README.md">English</a> · <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44">论文</a> · <a href="#实验结果">结果</a> · <a href="#快速开始">快速开始</a> · <a href="#数据与提示词">数据</a> · <a href="#引用">引用</a>
</p>

## 实验结果

CangjieBench 包含 164 道函数题和 84 道类实现题。两项评测使用同一组题目。代码生成要求模型根据题目描述编写仓颉代码，代码翻译则要求模型将 Python 参考解翻译为仓颉代码。

仅提供题目描述时，GPT-5 在 248 道题中解出 **12 道**。在提示词中加入[仓颉语法速查表](./Prompts/syntax_rule.md)后，解题数增至 **125 道**。

<p align="center">
    <img src="./assets/figures/tasks_zh.svg" width="820" alt="GPT-5 在 248 道文本生成代码任务上的首次通过率。直接提示 4.8%，文档检索 26.2%，代码检索 33.9%，语法约束 50.4%，Codex CLI 66.9%。">
</p>

<p align="center">
    每个标记代表一道题，各组按题号排列。使用 Codex CLI 时，GPT-5 解出 <strong>166 道题</strong>。<br>
    ClassEval 中有 57 份提交编译成功，其中 27 份通过全部测试，另 30 份以橙色圆环标出。
</p>

<p align="center">
    <a href="./Results/README_zh.md">六个模型的结果</a> · <a href="./Error_Analysis/README_zh.md">失败原因分析</a> · <a href="./Prompts/README_zh.md">提示词模板</a>
</p>

## 快速开始

[HumanEval 第 11 题](./CangjieBench-harbor/humaneval-11/)要求实现一个函数，对两个二进制字符串逐位异或。例如，`string_xor("010", "110")` 应返回 `"100"`。在这道题上，GPT-5 用五种方法生成的代码[均未通过编译](./Error_Analysis/README_zh.md#humaneval-11)。

使用参考解即可验证评测环境，无需调用模型。启动 Docker 并确认 `uv` 能调用 Harbor 命令行工具后，在仓库根目录运行以下命令。

```bash
task=CangjieBench-harbor/humaneval-11
uv run harbor run --path "$task" \
  --agent oracle --env docker \
  --n-concurrent 1 --yes
```

`oracle` 将[参考解](./CangjieBench-harbor/humaneval-11/solution/solve.sh)写入 `main.cj`。Harbor 在 `cjhcoder7/cangjiebench:1.0.0` 镜像中编译代码并运行[测试](./CangjieBench-harbor/humaneval-11/tests/test_cases.cj)。全部测试通过时，得分为 **1**。

要评测类实现题，将 `humaneval-11` 替换为 [`classeval-0`](./CangjieBench-harbor/classeval-0/)。如果已有模型生成的代码，可直接提交至 [HTTP 沙箱](#http-沙箱)评测。

## 数据与提示词

| 数据集 | 题量 | 示例 |
|:--|:--|:--|
| [HumanEval](./CangjieBench/HumanEval_Cangjie.jsonl) | 164 | [`11` · 字符串异或](./CangjieBench-harbor/humaneval-11/) |
| [ClassEval](./CangjieBench/ClassEval_Cangjie.jsonl) | 84 | [`"0"` · 访问过滤器](./CangjieBench-harbor/classeval-0/) |

每条 JSONL 记录包含 `id`、`prompt`、`solution` 和 `test` 四个字段。HumanEval 的 `id` 为整数，ClassEval 的 `id` 为字符串。仓颉参考解和测试用例仅用于评测，不应写入提示词。

- **文本生成代码（Text-to-Code）** 使用 `prompt` 中的题目描述。
- **代码翻译（Code-to-Code）** 在题目描述之外，还需提供 [HumanEval](./CangjieBench/HumanEval/Python/Solutions/) 或 [ClassEval](./CangjieBench/ClassEval/Python/Solutions/) 中同一编号的 Python 参考解。

[全部 Harbor 任务](./CangjieBench-harbor/) · [评测流程图](./assets/benchmark.png) · [代码语料库](./CangjieCodeCorpus/README_zh.md) · [语言手册](./CangjieDocCorpus/manual/source_zh_cn/) · [标准库文档](./CangjieDocCorpus/libs/std/)

## HTTP 沙箱

HTTP 沙箱可独立于 Harbor 运行。按[沙箱指南](./CangjieBench/README_zh.md)构建或加载镜像后，运行以下命令启动服务。

```bash
docker run -it -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:1.0
```

向 `/evaluate_humaneval` 或 `/evaluate_classeval` 发送 JSON 格式的 POST 请求。每次提交一道题，包含原始 `id`、模型生成的 `solution` 和超时时间 `timeout`（秒）。ClassEval 的每组测试单独计时，所有测试组均通过才算整题通过。

<details>
<summary>使用 HumanEval 第一条记录的参考解验证 API</summary>

在另一个终端中进入仓库根目录，运行以下命令。预期响应中 `passed` 的值为 `true`。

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

同一道题的题目描述、参考解和测试文件使用相同的编号。ClassEval 按文件名中的数字顺序执行各组测试，编号可以不连续。`main_function_passed` 仅表示最后一组测试的结果。

两个数据集的参考解均保存在 `Solutions/<id>.cj`。

- [HumanEval](./CangjieBench/HumanEval/Cangjie/) 的题目和测试分别放在 `Prompts/<id>.txt` 和 `Tests/<id>.cj`。
- [ClassEval](./CangjieBench/ClassEval/Cangjie/) 的题目和测试分别放在 `Prompts/<id>.cj` 和 `Tests/<id>/<group>.cj`。

如需更换基础镜像、修改任务说明或验证脚本，请编辑[共享模板](./tools/harbor/)。在仓库根目录运行以下命令。生成脚本仅依赖 Python 3.8 或更高版本的标准库。

```bash
# 只读检查 JSONL 和 Harbor 任务是否与源文件一致
python3 tools/build_tasks.py --check

# 修改源文件或模板后，同步更新两种格式
python3 tools/build_tasks.py --write
```

请检查脚本列出的多余任务目录和测试文件，并将生成结果与源文件一并提交。更新逐题评测记录或汇总指标后，运行 `python3 tools/render_figures.py` 重新生成中英文图表。

</details>

<details>
<summary>运行离线测试</summary>

[离线测试](./tests/)使用模拟的编译器输出，无需安装 Docker 或仓颉 SDK。根目录的 [requirements.txt](./requirements.txt) 还列出了检索实验和 Python 基线实验所需的依赖。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r CangjieBench/requirements.txt
python -m unittest discover -s tests -v
```

</details>

## 仓颉语言与项目许可

仓颉是华为开发的通用编程语言。本项目使用仓颉编译器（`cjc`）1.0.0，评测代码采用 [MIT 许可证](./LICENSE)。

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
