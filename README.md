<p align="center">
    <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cangjiebench-dark.webp">
        <img src="./assets/cangjiebench.webp" alt="CangjieBench" width="100%">
    </picture>
</p>

<p align="center">
    <strong>Evaluating language models on Cangjie code generation and translation</strong>
</p>

<p align="center">
    <a href="https://conf.researchr.org/details/eseiw-2026/eseiw-2026-esem---technical-track/44/Can-LLM-Coding-Assistants-Support-Emerging-Programming-Languages-An-Empirical-Study-"><img alt="ESEM 2026 Accepted" src="https://img.shields.io/badge/ESEM%202026-Accepted-087565.svg?labelColor=20394d"></a>
    <a href="https://arxiv.org/abs/2603.14501"><img alt="arXiv 2603.14501" src="https://img.shields.io/badge/arXiv-2603.14501-ac4026.svg?labelColor=20394d"></a>
    <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44"><img alt="DOI 10.4230/LIPIcs.ESEM.2026.44" src="https://img.shields.io/badge/DOI-10.4230%2FLIPIcs.ESEM.2026.44-235a90.svg?labelColor=20394d"></a>
    <a href="./CangjieBench/README.md"><img alt="Docker 2.0.0" src="https://img.shields.io/badge/Docker-2.0.0-086DD7?logo=docker&amp;logoColor=white&amp;labelColor=20394d"></a>
    <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-4a687a.svg?labelColor=20394d"></a>
</p>

<p align="center">
    <a href="./README_zh.md">中文</a> · <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44">Paper</a> · <a href="#results">Results</a> · <a href="#quickstart">Run</a> · <a href="#datasets-and-prompts">Data</a> · <a href="./CangjieBench/README.md">Docker</a> · <a href="#citation">Cite</a>
</p>

## Results

CangjieBench covers 164 functions and 84 classes. For each task, models generate Cangjie code from a problem statement in the Text-to-Code setting and translate a Python reference solution into Cangjie in the Code-to-Code setting.

In the original experiments with Cangjie 1.0.0, GPT-5 solved **12 of 248 tasks** from the problem statement alone. Adding a [Cangjie syntax guide](./Prompts/syntax_rule.md) to the prompt increased that count to **125**.

<p align="center">
    <img src="./assets/figures/tasks.svg" width="820" alt="GPT-5 Text-to-Code Pass@1 on 248 tasks. Direct prompting 4.8%, document retrieval 26.2%, code retrieval 33.9%, syntax guide 50.4%, Codex CLI 66.9%.">
</p>

<p align="center">
    Each mark represents one task, ordered by ID. GPT-5 solved <strong>166 tasks</strong> with Codex CLI.<br>
    In ClassEval, 57 solutions compiled. Of these, 27 passed all tests and 30 failed (orange rings).
</p>

<p align="center">
    <a href="./Results/README.md">All six models</a> · <a href="./Error_Analysis/README.md">Failure analysis</a> · <a href="./Prompts/README.md">Prompts</a>
</p>

## Quickstart

Both **Linux x86-64** images include 11 Cangjie SDKs and the matching stdx libraries. Choose one to get started.

| Goal | Docker Hub image | Tools |
|:--|:--|:--|
| [Run Cangjie code](#http-sandbox) | [`cjhcoder7/cangjie-sandbox:2.0.0`](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) | Docker, curl |
| [Evaluate a coding agent](#harbor) | [`cjhcoder7/cangjiebench:2.0.0`](https://hub.docker.com/r/cjhcoder7/cangjiebench) | Docker Compose, Python 3.8+, uv |

### HTTP sandbox

Start the service locally with Docker. You can run this example without cloning the repository.

```bash
docker pull cjhcoder7/cangjie-sandbox:2.0.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.0.0
```

Once the service is ready, list the installed SDKs and run a program with SDK 1.2.1.

```bash
curl -fsS http://127.0.0.1:8080/versions
curl -i http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{"sdk_version":"1.2.1","solution":"main() { println(42) }","timeout":30}'
```

Expect `"failure_kind": "passed"` and `"output": "42\n"`. Stop the service with `docker stop cangjie-sandbox`.

[Check both datasets](./CangjieBench/README.md#check-both-datasets-with-reference-answers) · [API](./CangjieBench/README.md#api) · [Switch SDKs](./CangjieBench/README.md#switch-cangjie-versions)

### Harbor

Run [HumanEval 11](./CangjieBench-harbor/humaneval-11/) from the repository root. The task asks for the bitwise XOR of two binary strings. For example, `string_xor("010", "110")` should return `"100"`.

```bash
docker pull cjhcoder7/cangjiebench:2.0.0
docker tag cjhcoder7/cangjiebench:2.0.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/CangjieBench-harbor/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

The oracle uses the reference solution and needs no model credentials. A successful run shows **Reward 1.0**. To try a class task, replace `humaneval-11` with `classeval-48`.

> **Reproducibility**　`latest` currently points to image `2.0.0`. The default SDK is `1.0.0`. Record the image digest, SDK version and repository commit for each run. See the [compatibility report](./Results/sdk_compatibility/alignment_en.md).

<details>
<summary>Use the original Harbor image 1.0.0</summary>

The checked-in tasks still use `cjhcoder7/cangjiebench:1.0.0`. Reproducing the paper’s scores also requires the corresponding dataset and grader revision.

```bash
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path CangjieBench-harbor/humaneval-11 \
  --agent oracle --env docker --n-concurrent 1 --yes
```

</details>

## Datasets and prompts

| JSONL | Tasks | Example |
|:--|:--|:--|
| [HumanEval](./CangjieBench/HumanEval_Cangjie.jsonl) | 164 functions | [`11` · String XOR](./CangjieBench-harbor/humaneval-11/) |
| [ClassEval](./CangjieBench/ClassEval_Cangjie.jsonl) | 84 classes | [`"0"` · Access filter](./CangjieBench-harbor/classeval-0/) |

Each JSONL record contains `id`, `prompt`, `solution` and `test`. HumanEval uses integer IDs and ClassEval uses string IDs. Keep the Cangjie reference solution and tests out of the model prompt.

- **Text-to-Code** uses the problem statement in `prompt`.
- **Code-to-Code** also includes the Python reference solution with the same ID from [HumanEval](./CangjieBench/HumanEval/Python/Solutions/) or [ClassEval](./CangjieBench/ClassEval/Python/Solutions/).

[All Harbor tasks](./CangjieBench-harbor/) · [Benchmark design](./assets/benchmark.png) · [Code corpus](./CangjieCodeCorpus/README.md) · [Language manual](./CangjieDocCorpus/manual/source_zh_cn/) · [Standard library](./CangjieDocCorpus/libs/std/)

## Maintaining tasks

<details>
<summary>Edit source files and regenerate JSONL and Harbor tasks</summary>

Use the same task ID for the prompt, reference solution and tests. ClassEval runs test groups in numerical order by filename. The numbers need not be consecutive. The last group determines `main_function_passed`.

Both suites store the reference solution in `Solutions/<id>.cj`.

- [HumanEval](./CangjieBench/HumanEval/Cangjie/) uses `Prompts/<id>.txt` and `Tests/<id>.cj`.
- [ClassEval](./CangjieBench/ClassEval/Cangjie/) uses `Prompts/<id>.cj` and `Tests/<id>/<group>.cj`.

To change the base image, instructions or verifier, edit the [shared templates](./tools/harbor/). Run the generator from the repository root. It requires Python 3.8 or later and uses only the standard library.

```bash
# Check the distributed JSONL and Harbor files without making changes
python3 tools/build_tasks.py --check

# Regenerate both formats after editing the sources or templates
python3 tools/build_tasks.py --write
```

Review any obsolete task directories or extra test files the generator reports. Commit the generated files together with their sources. After updating evaluation records or summaries, run `python3 tools/render_figures.py` to regenerate the charts in both languages.

</details>

<details>
<summary>Run the offline tests</summary>

The [test suite](./tests/) runs without Docker. Compiler-dependent checks are skipped when `cjc` is unavailable. The repository's [requirements.txt](./requirements.txt) lists additional dependencies for retrieval experiments and Python baselines.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r CangjieBench/requirements.txt
python -m unittest discover -s tests -v
```

</details>

## Cangjie and licensing

Cangjie is a general-purpose programming language developed by Huawei. The benchmark code is available under the [MIT license](./LICENSE).

[Research motivation](./assets/cangjie_challenge.png) · [Language website](https://cangjie-lang.cn/en) · [HarmonyOS resources](https://developer.huawei.com/consumer/cn/cangjie) · [Compiler](https://gitcode.com/Cangjie/cangjie_compiler) · [Runtime](https://gitcode.com/Cangjie/cangjie_runtime)

## Citation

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
