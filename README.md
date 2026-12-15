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
    <a href="./README_zh.md">中文</a> · <a href="#quickstart">Quickstart</a> · <a href="#results">Results</a> · <a href="#datasets-and-prompts">Data</a> · <a href="#citation">Cite</a>
</p>

**CangjieBench** tests whether language models can write Cangjie from a description or translate a Python solution into Cangjie. Our **248-task benchmark** accompanies a paper accepted to the **ESEM 2026 Technical Track**.

## Quickstart

Try [HumanEval 11](./CangjieBench-harbor/humaneval-11/). The task is to XOR two binary strings, so `010` and `110` should produce `100`. With Docker running and the Harbor CLI available to `uv`, run this command from the repository root.

```bash
task=CangjieBench-harbor/humaneval-11
uv run harbor run --path "$task" \
  --agent oracle --env docker \
  --n-concurrent 1 --yes
```

The `oracle` agent writes the [reference solution](./CangjieBench-harbor/humaneval-11/solution/solve.sh) to `main.cj`. Harbor uses the `cjhcoder7/cangjiebench:1.0.0` image to compile the code and run the [tests](./CangjieBench-harbor/humaneval-11/tests/test_cases.cj). Expect a reward of **1** when all tests pass. To try a class, replace `humaneval-11` with [`classeval-0`](./CangjieBench-harbor/classeval-0/).

Already have model outputs? Submit them directly to the [HTTP sandbox](#http-sandbox).

## Results

**How much does a syntax guide help?** All six models improved their first-attempt pass rate (Pass@1) on Text-to-Code when we included a [Cangjie syntax reference](./Prompts/syntax_rule.md) in the prompt. GPT-5 solved **125 tasks on the first attempt**, up from 12 with direct prompting.

<p align="center">
    <img src="./assets/figures/syntax.svg" width="720" alt="Text-to-Code Pass@1 for six models. GPT-5 improved from 4.8% to 50.4% and Kimi-K2 from 15.3% to 40.7% with a syntax guide.">
</p>

Pass@1 counts a task only when the solution compiles and passes every test. With compiler feedback in Codex CLI, GPT-5 solved 166 of 248 tasks (**66.9%**).

[Compare all five methods](./Results/README.md) · [Failure analysis](./Error_Analysis/README.md) · [Prompt templates](./Prompts/README.md)

## Datasets and prompts

| Dataset | Tasks | ID | Example |
|:--|:--|:--|:--|
| [HumanEval](./CangjieBench/HumanEval_Cangjie.jsonl) | 164 functions | `11` | [String XOR](./CangjieBench-harbor/humaneval-11/) |
| [ClassEval](./CangjieBench/ClassEval_Cangjie.jsonl) | 84 classes | `"0"` | [Access filter](./CangjieBench-harbor/classeval-0/) |

Each JSONL row contains `id`, `prompt`, `solution` and `test`. HumanEval IDs are integers and ClassEval IDs are strings. For Text-to-Code, give the model only the `prompt`. For Code-to-Code, also include the Python implementation with the same ID. Keep the Cangjie reference solution and tests out of the model context.

- **Reproduce generation** · [Prompts](./Prompts/README.md) · [HumanEval Python solutions](./CangjieBench/HumanEval/Python/Solutions/) · [ClassEval Python solutions](./CangjieBench/ClassEval/Python/Solutions/)
- **Build a retrieval corpus** · [Code examples](./CangjieCodeCorpus/README.md) · [Language manual](./CangjieDocCorpus/manual/source_zh_cn/) · [Standard library](./CangjieDocCorpus/libs/std/)
- **Explore the benchmark** · [Dataset and evaluation diagram](./assets/benchmark.png) · [All Harbor tasks](./CangjieBench-harbor/)

## HTTP sandbox

Follow the [sandbox guide](./CangjieBench/README.md) to build or load the image. The sandbox runs independently of Harbor.

```bash
docker run -it -p 127.0.0.1:8080:8080 \
  cangjie-sandbox:1.0
```

POST the original `id`, the generated `solution` and a `timeout` in seconds to `/evaluate_humaneval` or `/evaluate_classeval`. ClassEval gives each test group its own timeout. All groups must pass for the task to count as solved.

<details>
<summary>Check the API with the first HumanEval reference solution</summary>

Run this in a second terminal at the repository root. The response should include `"passed": true`.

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

<details>
<summary>Edit source files and regenerate JSONL and Harbor tasks</summary>

Keep the same numeric ID across a problem's prompt, reference solution and tests. ClassEval test filenames are sorted numerically and can have gaps. The last group determines `main_function_passed`.

| Source directory | Prompt | Reference solution | Tests |
|:--|:--|:--|:--|
| [HumanEval/Cangjie](./CangjieBench/HumanEval/Cangjie/) | `Prompts/<id>.txt` | `Solutions/<id>.cj` | `Tests/<id>.cj` |
| [ClassEval/Cangjie](./CangjieBench/ClassEval/Cangjie/) | `Prompts/<id>.cj` | `Solutions/<id>.cj` | `Tests/<id>/<group>.cj` |

Edit the [shared templates](./tools/harbor/) to change the base image, instructions or verifier. Run the following commands from the repository root with Python 3.8+ and the standard library.

```bash
# Check the distributed JSONL and Harbor files without making changes
python3 tools/build_tasks.py --check

# Regenerate both formats after editing the sources or templates
python3 tools/build_tasks.py --write
```

Review any obsolete tasks or extra tests the generator reports. Commit generated changes with their sources. After updating experiment summaries, run `python3 tools/render_figures.py` to refresh the bilingual charts.

</details>

<details>
<summary>Run the offline tests</summary>

The [tests](./tests/) simulate the compiler and run without Docker or the Cangjie SDK. The root [requirements.txt](./requirements.txt) also includes dependencies for retrieval and Python baselines.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r CangjieBench/requirements.txt
python -m unittest discover -s tests -v
```

</details>

## Cangjie and licensing

Huawei designed Cangjie as a general-purpose programming language. This benchmark uses Cangjie and `cjc` 1.0.0. The code is available under the [MIT license](./LICENSE).

[Research motivation](./assets/cangjie_challenge.png) · [Language website](https://cangjie-lang.cn/en) · [HarmonyOS resources](https://developer.huawei.com/consumer/cn/cangjie) · [Compiler](https://gitcode.com/Cangjie/cangjie_compiler) · [Runtime](https://gitcode.com/Cangjie/cangjie_runtime)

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
