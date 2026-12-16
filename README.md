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
    <a href="./docs/docker.md"><img alt="Docker images 2.1.0" src="https://img.shields.io/badge/-2.1.0-086DD7?logo=docker&amp;logoColor=white&amp;labelColor=20394d"></a>
    <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44"><img alt="DOI 10.4230/LIPIcs.ESEM.2026.44" src="https://img.shields.io/badge/DOI-10.4230%2FLIPIcs.ESEM.2026.44-235a90.svg?labelColor=20394d"></a>
    <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-4a687a.svg?labelColor=20394d"></a>
</p>

<p align="center">
    <a href="./README_zh.md">中文</a> · <a href="https://doi.org/10.4230/LIPIcs.ESEM.2026.44">Paper</a> · <a href="#results">Results</a> · <a href="#quickstart">Run</a> · <a href="#datasets-and-prompts">Data</a> · <a href="#citation">Cite</a>
</p>

## Results

CangjieBench evaluates how well language models implement 164 functions and 84 classes in Cangjie. Each task has two variants. Text-to-Code provides a problem statement. Code-to-Code also provides a Python reference solution to translate into Cangjie.

In our experiments with Cangjie SDK 1.0.0, GPT-5 solved **12 of 248 tasks** from the problem statements alone. Adding a [Cangjie syntax guide](./prompts/shared/syntax_rule.md) to the prompt raised that number to **125**.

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

Both [Docker images for release 2.1.0](./docs/docker.md) target **Linux x86-64** and include 11 Cangjie SDKs with matching standard extensions (stdx). The examples select SDK `1.2.1`. The HTTP service defaults to `1.0.0`.

| Workflow | Requirements |
|:--|:--|
| [HTTP sandbox](#http-sandbox) | Docker and curl |
| [Harbor](#harbor) | Docker Compose, Python 3.8+ and uv |

### HTTP sandbox

Use [cangjie-sandbox](https://hub.docker.com/r/cjhcoder7/cangjie-sandbox) to run a Cangjie program or grade an existing solution. This example works without a local checkout.

```bash
docker pull cjhcoder7/cangjie-sandbox:2.1.0
docker run --rm -d --name cangjie-sandbox \
  -p 127.0.0.1:8080:8080 cjhcoder7/cangjie-sandbox:2.1.0
```

Once the server is ready, list the installed SDKs and run a program that prints `42`.

```bash
curl -fsS http://127.0.0.1:8080/versions
curl -i http://127.0.0.1:8080/run_code \
  -H 'Content-Type: application/json' \
  -d '{"sdk_version":"1.2.1","solution":"main() { println(42) }","timeout":30}'
```

The response should include `"failure_kind": "passed"` and `"output": "42\n"`. To [evaluate a local file](./docs/evaluation.md#evaluate-a-local-file), keep the server running and submit the integer task ID with the source code. When finished, run `docker stop cangjie-sandbox`.

[Guide](./docs/evaluation.md) · [Reference solutions](./docs/evaluation.md#check-both-datasets-with-reference-answers) · [API](./docs/evaluation.md#api) · [Switch SDKs](./docs/docker.md#switch-cangjie-versions)

### Harbor

Use the [cangjiebench](https://hub.docker.com/r/cjhcoder7/cangjiebench) toolchain to evaluate coding agents. The example below checks the reference solution for [HumanEval 11](./datasets/humaneval/cangjie/prompts/11.txt), a bitwise XOR task where `string_xor("010", "110")` should return `"100"`.

From the [repository root](#repository-layout), generate tasks for SDK `1.2.1` and run the example with image `2.1.0`. The checked-in tasks under [`tasks/`](./tasks/) use the original `1.0.0` image.

```bash
docker pull cjhcoder7/cangjiebench:2.1.0
docker tag cjhcoder7/cangjiebench:2.1.0 cangjie-toolchain:local

sdk=1.2.1
python3 tools/build_tasks.py --write --sdk-version "$sdk"
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path "build/harbor/$sdk/tasks/humaneval-11" \
  --agent oracle --env docker --n-concurrent 1 --yes
```

The `oracle` agent uses the reference solution and requires no model credentials. A successful run shows **Reward 1.0**. Replace `humaneval-11` with `classeval-48` to check a class implementation.

[Harbor guide](./docs/evaluation.md#harbor) · [SDK report](./results/sdk_compatibility/alignment_en.md) · [Error analysis](./results/error_analysis/README.md#humaneval-11)

<details>
<summary>Use the original Harbor image 1.0.0</summary>

The 248 tasks in [`tasks/`](./tasks/) use `cjhcoder7/cangjiebench:1.0.0`. Reproducing the paper’s scores also requires the corresponding dataset and grader revision.

```bash
uv run --python 3.12 --with harbor==0.28.0 harbor run \
  --path tasks/humaneval-11 \
  --agent oracle --env docker --n-concurrent 1 --yes
```

</details>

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
| [`tasks/`](./tasks/) | 248 Harbor tasks for the original `1.0.0` image |
| [`sandbox/`](./sandbox/) · [`docker/`](./docker/) | HTTP server, verifier, Dockerfiles and SDK configuration |
| [`prompts/`](./prompts/README.md) · [`corpora/`](./corpora/) | Generation and translation templates, syntax guide and retrieval corpora |
| [`results/`](./results/README.md) | Model outputs, scores, error labels and SDK compatibility reports |
| [`tools/`](./tools/) · [`tests/`](./tests/) | Task generation, image builds, evaluation, plotting and regression tests |
| [`docs/`](./docs/) | [Docker guide](./docs/docker.md) · [Evaluation guide](./docs/evaluation.md) |

[SDK-specific tasks](./docs/evaluation.md#harbor) go in `build/harbor/<SDK>/tasks/`. Git ignores local output under `build/`.

<details>
<summary>Update scripts that use the previous layout</summary>

Update scripts that use the [previous layout](https://github.com/cjhCoder7/CangjieBench/tree/412d4a5c00d6a1ab9af348b914bfa0ccc111ab9c). Each line maps an old path to its replacement, relative to the repository root.

**Tasks and datasets**

- `CangjieBench-harbor/` → [`tasks/`](./tasks/)
- `build/harbor/<SDK>/CangjieBench-harbor/` → `build/harbor/<SDK>/tasks/`
- `CangjieBench/*_Cangjie.jsonl` → `datasets/*_Cangjie.jsonl`
- `CangjieBench/HumanEval/Cangjie/Prompts/` → [`datasets/humaneval/cangjie/prompts/`](./datasets/humaneval/cangjie/prompts/)
- `CangjieBench/ClassEval/Python/Solutions/` → [`datasets/classeval/python/solutions/`](./datasets/classeval/python/solutions/)

**Sandbox and images**

- `CangjieBench/README.md` → [`docs/docker.md`](./docs/docker.md) · [`docs/evaluation.md`](./docs/evaluation.md)
- `CangjieBench/app.py` → [`sandbox/app.py`](./sandbox/app.py)
- `CangjieBench/Dockerfile` → [`docker/legacy/Dockerfile`](./docker/legacy/Dockerfile)
- `CangjieBench/Dockerfile.multi` → [`docker/Dockerfile`](./docker/Dockerfile)
- `CangjieBench/docker/sdks.json` → [`docker/sdk/versions.json`](./docker/sdk/versions.json)
- `CangjieBench/stdx/sha256.json` → [`docker/stdx/versions.json`](./docker/stdx/versions.json)

**Prompts and corpora**

- `Prompts/prompt_direct.md` → [`prompts/generation/prompt_direct.md`](./prompts/generation/prompt_direct.md)
- `Prompts/prompt_direct_trans.md` → [`prompts/translation/prompt_direct_trans.md`](./prompts/translation/prompt_direct_trans.md)
- `Prompts/syntax_rule.md` → [`prompts/shared/syntax_rule.md`](./prompts/shared/syntax_rule.md)
- `CangjieCodeCorpus/` → [`corpora/code/`](./corpora/code/)
- `CangjieDocCorpus/` → [`corpora/documentation/`](./corpora/documentation/)

**Results and annotations**

- `Results/Text_to_Code/Direct/` → [`results/text_to_code/direct/`](./results/text_to_code/direct/)
- `Results/Code_to_Code/RAG(Doc)/` → [`results/code_to_code/rag_doc/`](./results/code_to_code/rag_doc/)
- `Results/Python/Direct/` → [`results/python/direct/`](./results/python/direct/)
- `Results/Pass10/` → [`results/pass_at_10/`](./results/pass_at_10/)
- `Error_Analysis/` → [`results/error_analysis/`](./results/error_analysis/)

Run `python3 tools/build_tasks.py --check` from the repository root to verify the checked-in datasets and tasks. [Regenerate Harbor tasks](./docs/evaluation.md#harbor) for each SDK you use.

</details>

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
