# HTTP 与 Harbor 评测一致性

[English](./alignment_en.md) · [逐版本统计](./alignment.csv) · [构建与复现](../../docs/evaluation_zh.md#比对所有版本) · [上一次标准库评测](./README.md)

2026 年 12 月 16 日，在 Linux x86-64 上用 [11 个 SDK](../../docker/sdk/versions.json) 和[配套的 stdx](../../docker/stdx/versions.json) 运行参考答案。HTTP 沙箱和 Harbor 验证器各执行 **6,490 组测试**，全部通过。每组的 SDK、stdx、退出码、判分和编译警告均一致。论文中的模型成绩沿用原始实验结果。

| 每个 SDK | 题目 | 测试组 |
|:--|--:|--:|
| HumanEval | 164 | 164 |
| ClassEval | 84 | 426 |
| **合计** | **248** | **590** |

## 2.1.0 发布验证

两个[发布镜像](../../docs/docker_zh.md)来自[同一份源码](https://github.com/cjhCoder7/CangjieBench/commit/a0959633e60ffea6b815b05d1d2db9568b6e107f)。HTTP 镜像复用工具链的 14 个镜像层，另行加入题库和服务依赖。

- 每个入口跑完 11 个 SDK、共 2,728 次参考答案评测。判分、退出码和编译警告逐组一致，[汇总表](./alignment.csv)与 2.0.0 相同。
- 在每个 SDK 上用 Harbor 0.28.0 和 Docker Compose 实跑 HumanEval 11 和 ClassEval 48。22 次 oracle 评测均得 1 分，55 组日志与 HTTP 结果一致。
- SDK 1.0.0 和 1.2.1 分别通过 37 项自动化测试。用整数 `48` 和旧格式 `"48"` 提交 ClassEval 第 48 题，四组测试的结果一致。

## 2.0.0 验证记录

- HTTP 将 JSONL 中的参考答案分别提交到函数和类评测接口。Harbor 全量检查在工具链容器中批量运行生成任务的参考解和验证器，使用独立临时目录代替每题的容器挂载点。
- 另外使用 Harbor 0.28.0、Docker Compose 和 oracle 智能体，在每个 SDK 上运行 HumanEval 11 和 ClassEval 24。22 次均得 1 分，日志中的组结果和 HTTP 一致。全量检查没有逐题启动 Harbor CLI。
- 每个版本另跑 10 个对照用例，包括 stdx JSON 解析、含有错误字样的警告、普通文本输出、编译失败、运行异常、错误答案及应抛异常却正常返回的实现。110 次对照的两端结果都符合预期。
- 原版 `cjhcoder7/cangjiebench:1.0.0` 验证了全部 14 道此次改动的题以及 ClassEval 12、48，16 次均得 1 分。此前的四版本 HTTP 镜像和 11 版本 stdx 镜像使用各自原有数据复跑这 14 道题，分别通过 56 和 154 次。
- 2.0.0 发布镜像在 SDK 1.0.0 和 1.2.1 上均通过了 29 项自动化测试。

### ClassEval 48 复测

第 48 题在首次全量评测后更新。HTTP 与 Harbor CLI 各复测 11 个 SDK 的 44 组测试，全部通过，逐组判分、退出码和警告一致。当时的汇总沿用其余 247 题的上轮数据。原始 1.0.0 镜像也通过了更新后的四个测试组。另在禁用网络并故意设置错误 `HOSTNAME` 的容器中验证了所有 SDK 返回的实际主机名。

[题目](../../datasets/classeval/cangjie/prompts/48.cj)沿用原测试约定，仅对 `0.0.0.0` 返回本机名称。其他地址及非法输入返回 `None`，无需反向 DNS。Python 参考答案和测试也已对齐。此前题面中的外网域名示例与原测试要求不一致。由于模型输入变更，比较历史模型表现时应记录题库版本。

## 评分变化

两个多版本入口现在都把同一组测试追加到提交代码，共享编译脚本和判分实现。旧版单独编译测试文件的做法可能让测试使用到提交代码缺失的导入。原始 Harbor 目录继续使用旧编译方式，复现新版结果请按版本生成任务。

- ClassEval 24 的断言先前只打印失败文本。现在会抛出异常，避免仅检查进程退出码的验证器误判。
- ClassEval 39、57、93 的四个异常测试原先能捕获断言自身抛出的异常。现在只有被测调用抛出异常才能通过。
- 多版本模式下，普通输出中的 `fail` 子串和编译警告中的源码片段不再导致成功执行被判失败。上面的判分修正可能影响模型答案，未重算或覆盖论文成绩。比较历史结果时，请记录评测代码版本和题库版本。

## 编译警告

以下数字按单条评测路径计数。一个测试组可产生多条警告，同一方法也会随不同组重复编译。6,490 组中有 1,776 组产生警告，累计 4,655 条。没有全局禁用编译器警告。

| 类别 | 次数 | 处理 |
|---|---:|---|
| 未使用的方法 | 4,150 | SDK 1.1.x、1.2.x 按组编译时会报告未在当前组调用的方法。保留完整类接口。 |
| 未使用的导入 | 340 | 涉及 13 道 ClassEval 题。部分测试组需要 `std.math.abs`，其余组没有使用。保留跨组依赖。 |
| 不可达分支 | 160 | SDK 1.0.0、1.0.1、1.0.3、1.0.4 对 ClassEval 9、65 的循环结果发出警告。专项输入验证了进位、反转和补位分支。 |
| 未使用的变量 | 5 | 仅 1.0.0 报告 ClassEval 9 的 `temp` 和 HumanEval 163 的 `lower`。交换和循环都实际引用了变量，专项测试通过。 |
| 已弃用的函数 | 0 | 第 48 题已去除旧调用，每条路径减少 55 条警告。 |

[官方文档](https://cj-docs.gitcode.com/zh/1.2.1/libs/std/posix/posix_package_api/posix_package_funcs.html)已将旧接口标为弃用，[IPAddress.hostName](https://cj-docs.gitcode.com/zh/1.2.1/libs/std/net/net_package_api/net_package_classes.html) 仍标注为未实现。参考答案通过 `std.fs.File.readFrom` 读取 Linux 的 `/proc/sys/kernel/hostname`，去掉末尾换行。所有 SDK 共享一份代码，需要容器可读该文件。无需额外软件包、环境变量或按版本配置。

HTTP 请求中设置 `"include_warnings": true` 可按组读取警告，Harbor 在 `verifier/groups.json` 中记录相同摘要。Docker Buildx 的 Dockerfile 静态检查无警告。未配置 Buildx 的 Docker CLI 会提示旧构建器即将弃用，可安装或启用 Buildx 后再构建。
