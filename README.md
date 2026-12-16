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
    <a href="./docs/docker.md"><img alt="Docker images" src="https://img.shields.io/badge/-Docker-086DD7?logo=docker&amp;logoColor=white&amp;labelColor=20394d"></a>
    <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/MIT-4a687a.svg"></a>
</p>

<p align="center">
    <a href="./README_zh.md">中文</a> · <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44">Paper</a> · <a href="#results">Results</a> · <a href="#quickstart">Run</a> · <a href="#datasets-and-prompts">Data</a> · <a href="#citation">Cite</a>
</p>

## Results

CangjieBench tests how well language models implement 164 functions and 84 classes in Cangjie. In Text-to-Code, the model works from a problem statement. In Code-to-Code, it also receives a Python reference solution to translate into Cangjie.

In the paper's experiments with Cangjie SDK `1.0.0`, GPT-5 solved **12 of 248 tasks** from the problem statements alone. With a [Cangjie syntax guide](./prompts/shared/syntax_rule.md), it solved **125**.

<p align="center">
    <img src="./assets/figures/tasks.svg" width="820" alt="GPT-5 Text-to-Code Pass@1 on 248 tasks. Direct prompting 4.8%, document retrieval 26.2%, code retrieval 33.9%, syntax guide 50.4%, Codex CLI 66.9%.">
</p>

<p align="center">
    Each mark represents one task, ordered by ID. GPT-5 solved <strong>166 tasks</strong> with Codex CLI.<br>
    In ClassEval, 57 solutions compiled. Of these, 27 passed all tests and 30 failed (orange rings).
</p>

<p align="center">
    <a href="./results/README.md">All six models</a> · <a href="./results/error_analysis/README.md">Failure analysis</a> · <a href="./prompts/README.md">Prompts</a>
</p>

## Quickstart

Use the [HTTP sandbox](#http-sandbox) to grade existing code or [Harbor](#harbor) to evaluate a coding agent. Both examples use the [Docker Hub images](./docs/docker.md) for Linux x86-64 and Cangjie SDK `1.2.1`.

### HTTP sandbox

This example requires only Docker and curl. You can run it without cloning the repository.

```bash
docker run --pull=always --rm -d \
  --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 \
  -e CANGJIE_VERSION=1.2.1 \
  cjhcoder7/cangjie-sandbox:latest
```

Run a program that prints `42`.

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

Expect `"42\n"` in the `output` field. Keep the service running to [evaluate a local file](./docs/evaluation.md#evaluate-a-local-file). When finished, run `docker stop cangjie-sandbox`.

[Reference solutions](./docs/evaluation.md#check-both-datasets-with-reference-answers) · [Switch SDKs](./docs/docker.md#switch-cangjie-versions) · [API](./docs/evaluation.md#api)

### Harbor

The repository includes [248 ready-to-run tasks](./tasks/). With Docker Compose and uv installed, run [HumanEval 11](./datasets/humaneval/cangjie/prompts/11.txt) from the repository root.

```bash
docker pull cjhcoder7/cangjiebench:latest
uv run --python 3.12 --with harbor==0.28.0 \
  harbor run --path tasks/humaneval-11 \
  --agent oracle --env docker --yes
```

The `oracle` agent runs the reference solution without a model API key. Expect a reward of **1.0**. Replace `humaneval-11` with `classeval-48` to check a class implementation.

[Evaluation guide](./docs/evaluation.md) · [Select an SDK](./docs/evaluation.md#harbor) · [SDK report](./results/sdk_compatibility/alignment_en.md)

## Datasets and prompts

| JSONL | Tasks | Example |
|:--|:--|:--|
| [HumanEval](./datasets/HumanEval_Cangjie.jsonl) | 164 functions | [`11` · String XOR](./tasks/humaneval-11/) |
| [ClassEval](./datasets/ClassEval_Cangjie.jsonl) | 84 classes | [`48` · IP validation](./tasks/classeval-48/) |

Each JSONL record contains `id`, `prompt`, `solution` and `test`. Both suites use integer IDs. Use the dataset name and ID together to identify a task. Keep the Cangjie reference solution and tests out of the model prompt.

- **Text-to-Code** uses the problem statement in `prompt`.
- **Code-to-Code** also includes the Python reference solution with the same ID from [HumanEval](./datasets/humaneval/python/solutions/) or [ClassEval](./datasets/classeval/python/solutions/).

**Data** · [Format](./datasets/README.md) · [Harbor tasks](./tasks/) · [Design](./assets/benchmark.png)<br>
**Retrieval** · [Code](./corpora/code/README.md) · [Manual](./corpora/documentation/manual/source_zh_cn/) · [Standard library](./corpora/documentation/libs/std/)

## Repository layout

| Directory | Contents |
|:--|:--|
| [`datasets/`](./datasets/README.md) | Task sources, reference solutions, tests and JSONL files for both suites |
| [`tasks/`](./tasks/) | 248 ready-to-run Harbor tasks |
| [`sandbox/`](./sandbox/) · [`docker/`](./docker/) | HTTP server, verifier, Dockerfiles and SDK configuration |
| [`prompts/`](./prompts/README.md) · [`corpora/`](./corpora/) | Generation and translation templates, syntax guide and retrieval corpora |
| [`results/`](./results/README.md) | Model outputs, scores, error labels and SDK compatibility reports |
| [`tools/`](./tools/) · [`tests/`](./tests/) | Task generation, image builds, evaluation, plotting and regression tests |
| [`docs/`](./docs/) | [Docker guide](./docs/docker.md) · [Evaluation guide](./docs/evaluation.md) |

## Maintaining tasks

Edit the [task sources](./datasets/README.md#edit-a-task) or the [shared Harbor templates](./tools/harbor/). Run the generator from the repository root with Python 3.8 or later. It uses only the standard library.

```bash
python3 tools/build_tasks.py --write
python3 tools/build_tasks.py --check
```

`--write` updates both JSONL files and the top-level `tasks/`. Run `--check` alone for a read-only comparison. After editing experiment records, run `python3 tools/render_figures.py` to refresh the charts in both languages.

<details>
<summary>Run the offline tests</summary>

The [test suite](./tests/) runs without Docker. Compiler-dependent checks are skipped when `cjc` is unavailable. The repository's [requirements.txt](./requirements.txt) lists additional dependencies for retrieval experiments and Python baselines.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r sandbox/requirements.txt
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
