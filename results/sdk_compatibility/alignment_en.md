# HTTP and Harbor results

[中文](./alignment.md) · [Per-SDK results](./alignment.csv) · [Reproduce the comparison](../../docs/evaluation.md#compare-all-versions) · [Earlier SDK-only run](./README.md)

On 16 December 2026, the HTTP sandbox and the Harbor verifier agreed on **6,490 test groups** across [11 SDKs](../../docker/sdk/versions.json) with [matching stdx libraries](../../docker/stdx/versions.json). Every reference answer passed on Linux x86-64. These results measure the reference implementations. The model scores reported in the paper remain unchanged.

| Per SDK | Tasks | Test groups |
|:--|--:|--:|
| HumanEval | 164 | 164 |
| ClassEval | 84 | 426 |
| **Total** | **248** | **590** |

## Release 2.1.0

Both [published images](../../docs/docker.md) use [the same source revision](https://github.com/cjhCoder7/CangjieBench/commit/a0959633e60ffea6b815b05d1d2db9568b6e107f). The HTTP sandbox shares all 14 layers of the toolchain image and adds the datasets and server dependencies.

- Each evaluator ran 2,728 reference answers across 11 SDKs. Verdicts, exit codes and compiler warnings matched for every group. The [summary](./alignment.csv) is identical to the 2.0.0 results.
- We also ran HumanEval 11 and ClassEval 48 on each SDK with Harbor 0.28.0 and Docker Compose. The oracle scored 1 in all 22 trials. Logs for all 55 groups matched the HTTP results.
- SDKs 1.0.0 and 1.2.1 each passed 37 automated tests. Submitting ClassEval 48 with integer `48` and the older string `"48"` produced the same results in all four groups.

## Release 2.0.0

The HTTP run submitted the JSONL reference answers to the two evaluation endpoints. The Harbor run executed the generated solutions and verifier in a toolchain container, with a temporary directory for each task. We compared SDK and stdx versions, exit codes, verdicts and compiler warnings for every group.

- **Harbor CLI** · The oracle scored 1 on HumanEval 11 and ClassEval 24 with each SDK using Harbor 0.28.0 and Docker Compose. All 22 trials matched the batch results.
- **Grading controls** · Ten cases per SDK covered JSON parsing with stdx, warnings containing error text, normal output, compilation errors, runtime exceptions, wrong answers and missing exceptions. Both paths returned the expected results for all 110 cases.
- **Earlier releases** · The original `cjhcoder7/cangjiebench:1.0.0` image passed the 14 tasks changed in the initial comparison plus ClassEval 12 and 48. The previous four-SDK sandbox and the previous 11-SDK sandbox with stdx passed 56 and 154 runs respectively on their copies of the 14 tasks.

### ClassEval 48 follow-up

After the initial run, we clarified [the hostname task](../../datasets/classeval/cangjie/prompts/48.cj) and aligned its Python reference and tests. Only `0.0.0.0` returns the local hostname. All other inputs return `None`. The previous DNS example conflicted with the tests.

We reran all four groups on each SDK through both HTTP and the Harbor CLI. Both paths passed all 44 groups and produced identical diagnostics. The 2.0.0 summary kept the earlier results for the other 247 tasks. The original 1.0.0 image also passed the revised tests. We verified the hostname with networking disabled and a deliberately incorrect `HOSTNAME` environment variable.

## Grading changes

Both versioned paths append each test group to the submission and share the compiler and grader. The original Harbor directories still compile separate files, which can give tests access to imports missing from the submission.

- ClassEval 24 now throws an exception when an assertion fails. The old verifier could award credit when the test printed a failure and exited successfully.
- Four checks in ClassEval 39, 57 and 93 now catch only exceptions from the tested call. Previously they could catch their own failed assertion.
- Ordinary output containing the substring `fail` and source excerpts in compiler warnings no longer turn a successful run into a failure.

These changes can affect model scores. Record the repository revision along with the SDK version and image digest.

## Compiler warnings

Each path recorded 4,655 warnings in 1,776 groups. A method compiled for multiple groups can generate the same warning more than once.

| Category | Count | Interpretation |
|:--|--:|:--|
| Unused function | 4,150 | SDKs 1.1.x and 1.2.x report methods that a particular ClassEval group does not call. |
| Unused import | 340 | For 13 ClassEval tasks, only some groups use `std.math.abs`. |
| Unreachable block | 160 | SDKs 1.0.0 through 1.0.4 flagged branches in ClassEval 9 and 65. Separate examples exercised the carry and number formatting code. |
| Unused variable | 5 | Only 1.0.0 flagged `temp` in ClassEval 9 and `lower` in HumanEval 163. Both are used and the targeted checks passed. |
| Deprecated function | 0 | The ClassEval 48 update removed 55 warnings per path. |

ClassEval 48 reads `/proc/sys/kernel/hostname` with `std.fs.File.readFrom` and removes the final newline. The container must allow access to this Linux file. The SDK documentation marks [gethostname](https://cj-docs.gitcode.com/zh/1.2.1/libs/std/posix/posix_package_api/posix_package_funcs.html) as deprecated and [IPAddress.hostName](https://cj-docs.gitcode.com/zh/1.2.1/libs/std/net/net_package_api/net_package_classes.html) as unimplemented.

Use `"include_warnings": true` in an HTTP request or open `verifier/groups.json` in the Harbor trial logs to inspect the warnings.
