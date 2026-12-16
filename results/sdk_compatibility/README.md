# SDK compatibility

[← Home](../../README.md) · [中文](./README_zh.md) · [Results](../README.md) · [Reproduce](../../docs/evaluation.md#compare-all-versions)

## Release 2.1.0

On Linux x86-64, the HTTP sandbox and Harbor verifier each ran 590 test groups per SDK. All **6,490 groups** passed on each path across 11 SDKs with matching stdx libraries. The comparison used reference solutions. The [model scores](../README.md#pass1) come from the paper's experiments with SDK 1.0.0.

- The [HTTP and Harbor comparison](./alignment_en.md) covers the batch runs and the separate Harbor CLI checks.
- The [compiler warning chart](./alignment_en.md#compiler-warnings) shows how many groups issued warnings on each SDK.
- The [per-SDK summary](./alignment.csv) lists the exact SDK and stdx versions, task counts and warning categories.

## Earlier standard-library run

On 16 December 2026, the [HTTP evaluator](../../tools/evaluate_versions.py) ran 164 HumanEval and 84 ClassEval reference solutions on each of the 11 non-beta SDKs from 1.0.0 through 1.2.1 in the [official download list](https://cangjie-lang.cn/download/1.2.1). Each SDK ran 590 test groups with its bundled standard library. The evaluator checked the version response header, number of groups, exit codes and test outcomes. It used 28 concurrent requests and a 600-second limit per group.

[Summary by version](./summary.csv) · [Individual tasks and first-run failures](./tasks.csv) · [Build options](../../docs/docker.md#build-from-source)

The initial run passed 6,485 of 6,490 groups. All five failures involved random sampling in two reference solutions.

- [ClassEval 12](../../datasets/classeval/cangjie/solutions/12.cj) could select index 52 in a 52-card deck. The upper bound now limits each swap to indices from zero through the current position.
- [ClassEval 58](../../datasets/classeval/cangjie/solutions/58.cj) could select the same cell twice. Sampling without replacement now stops when the board is full, including when the requested count exceeds capacity.

The scoring tests stayed unchanged. The [ClassEval 12 starter](../../datasets/classeval/cangjie/prompts/12.cj) now includes the corrected shuffle. The [ClassEval 58 Python reference](../../datasets/classeval/python/solutions/58.py) also samples without replacement. We reran all nine groups of these two tasks on every SDK, including the versions that initially passed. All 99 retested groups passed. Final totals use these results and the first run for the other 246 tasks per SDK. The two fixes also passed 1,000 deck-size checks and 1,000 board-count checks per SDK.

Additional checks were run separately from the 6,490 groups. Harbor's oracle earned a reward of 1 on HumanEval 11 and ClassEval 0 on each SDK. The optional HTTP image paired each SDK with the [pinned stdx release](../../docker/stdx/versions.json). Each pair compiled and ran a JSON parsing example, HumanEval 11 and ClassEval 12 and 58. This covers a sample of stdx functionality. The original model scores have not been recomputed.
