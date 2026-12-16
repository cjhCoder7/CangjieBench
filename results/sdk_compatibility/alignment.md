# HTTP 与 Harbor 评测一致性

[← 首页](../../README_zh.md) · [English](./alignment_en.md) · [SDK](./README_zh.md) · [警告](#编译警告) · [复现](../../docs/evaluation_zh.md#比对所有版本)

2026 年 12 月 16 日，我们在 Linux x86-64 上使用 [11 个 SDK](../../docker/sdk/versions.json) 及[配套的 stdx](../../docker/stdx/versions.json) 运行参考解。HTTP 沙箱和 Harbor 验证器各执行 **6,490 组测试**，全部通过。逐组比对的 SDK、stdx、退出码、判分结果和编译警告均一致。

[逐版本统计](./alignment.csv) · [早期标准库评测](./README_zh.md#早期标准库评测) · [论文中的模型成绩](../README_zh.md)

| 每个 SDK | 题目 | 测试组 |
|:--|--:|--:|
| HumanEval | 164 | 164 |
| ClassEval | 84 | 426 |
| **合计** | **248** | **590** |

## 2.1.0 发布验证

两个[发布镜像](../../docs/docker_zh.md)来自[同一份源码](https://github.com/cjhCoder7/CangjieBench/commit/a0959633e60ffea6b815b05d1d2db9568b6e107f)。HTTP 镜像复用工具链的 14 个镜像层，另行加入题库和服务依赖。

- **批量验证**　两种方式各完成 2,728 次评测（248 份参考解 × 11 个 SDK）。Harbor 侧在工具链容器中直接运行验证器。[汇总结果](./alignment.csv)与 2.0.0 一致。
- **Harbor CLI 抽查**　在每个 SDK 上使用 Harbor 0.28.0 和 Docker Compose 运行 HumanEval 11 和 ClassEval 48。22 次 `oracle` 评测均得 1 分，55 组测试的日志与 HTTP 结果一致。
- **回归测试**　SDK 1.0.0 和 1.2.1 各通过 37 项测试。提交 ClassEval 第 48 题时，整数 `48` 与字符串 `"48"` 对应的四组结果一致。

## 编译警告

每种评测方式执行的 6,490 组测试中，有 **1,776 组**产生了 **4,655 条**编译警告。同一组可以产生多条警告，同一方法也可能在不同测试组中重复编译。所有测试组均通过。

<p align="center">
    <img src="../../assets/figures/sdk_warnings_zh.svg" width="720" alt="每个 SDK 运行 590 组测试。1.0 系列中有 11 至 44 组产生警告，所测的 1.1 和 1.2 系列均为 313 组。">
</p>

<p align="center">
    每个 SDK 运行 590 组测试，同一组出现多条警告时，图中只计一次。<br>
    下表统计警告条数。<a href="./alignment.csv">查看逐版本数据</a>
</p>

| 类别 | 次数 | 处理 |
|---|---:|---|
| 未使用的方法 | 4,150 | SDK 1.1.x、1.2.x 按组编译时会报告未在当前组调用的方法。保留完整类接口。 |
| 未使用的导入 | 340 | 涉及 13 道 ClassEval 题。部分测试组需要 `std.math.abs`，其余组没有使用。保留跨组依赖。 |
| 不可达分支 | 160 | SDK 1.0.0、1.0.1、1.0.3、1.0.4 对 ClassEval 9、65 的循环结果发出警告。专项输入验证了进位、反转和补位分支。 |
| 未使用的变量 | 5 | 仅 1.0.0 报告 ClassEval 9 的 `temp` 和 HumanEval 163 的 `lower`。交换和循环都实际引用了变量，专项测试通过。 |
| 已弃用的函数 | 0 | 第 48 题已去除旧调用，每条路径减少 55 条警告。 |

[官方文档](https://cj-docs.gitcode.com/zh/1.2.1/libs/std/posix/posix_package_api/posix_package_funcs.html)已将旧接口标为弃用，[IPAddress.hostName](https://cj-docs.gitcode.com/zh/1.2.1/libs/std/net/net_package_api/net_package_classes.html) 仍标注为未实现。参考解通过 `std.fs.File.readFrom` 读取 Linux 的 `/proc/sys/kernel/hostname`，去掉末尾换行。所有 SDK 共享一份代码，需要容器可读该文件。无需额外软件包、环境变量或按版本配置。

HTTP 请求中设置 `"include_warnings": true` 可按组读取警告，Harbor 在 `verifier/groups.json` 中记录相同摘要。Docker Buildx 的 Dockerfile 静态检查无警告。未配置 Buildx 的 Docker CLI 会提示旧构建器即将弃用，可安装或启用 Buildx 后再构建。

## 评分变化

多版本 HTTP 沙箱和 Harbor 验证器均将每组测试追加到提交代码末尾，共用编译脚本和判分程序。顶层 [`tasks/`](../../tasks/) 仍将提交代码与测试文件分开编译，测试文件中的导入可能掩盖提交代码缺少导入的问题。复现新版结果时，请[按 SDK 生成任务](../../docs/evaluation_zh.md#harbor)。

- ClassEval 24 的断言先前只打印失败文本。现在会抛出异常，避免仅检查进程退出码的验证器误判。
- ClassEval 39、57、93 的四个异常测试原先能捕获断言自身抛出的异常。现在只有被测调用抛出异常才能通过。
- 多版本模式下，普通输出中的 `fail` 子串和编译警告中的源码片段不再导致成功执行被判失败。

判分规则的变化可能影响模型得分。论文成绩沿用原实验结果。比较历史结果时，请记录仓库提交号、SDK 版本和镜像摘要。

## 2.0.0 验证记录

- HTTP 沙箱通过两个评测接口接收 JSONL 文件中的参考解。Harbor 在工具链容器中批量运行生成任务的参考解和验证器，每道题使用独立的临时目录。
- 另外使用 Harbor 0.28.0、Docker Compose 和 oracle 智能体，在每个 SDK 上运行 HumanEval 11 和 ClassEval 24。22 次均得 1 分，日志中的组结果和 HTTP 一致。全量检查没有逐题启动 Harbor CLI。
- 每个版本另行验证 10 个对照用例，包括 stdx JSON 解析、含有错误字样的警告、普通文本输出、编译失败、运行异常、错误答案及应抛异常却正常返回的实现。110 次对照的两端结果都符合预期。
- 原版 `cjhcoder7/cangjiebench:1.0.0` 在本轮修改的 14 道题及 ClassEval 12、48 上均得 1 分。早期 HTTP 镜像（4 个 SDK）和带 stdx 的镜像（11 个 SDK）分别用各自的题库复测这 14 道题，56 次和 154 次评测均通过。
- 2.0.0 发布镜像在 SDK 1.0.0 和 1.2.1 上均通过了 29 项自动化测试。

### ClassEval 48 复测

第 48 题在首次全量评测后更新。HTTP 与 Harbor CLI 各复测 11 个 SDK 的 44 组测试，全部通过，逐组判分、退出码和警告一致。当时的汇总沿用其余 247 题的上轮数据。原始 1.0.0 镜像也通过了更新后的四个测试组。另在禁用网络并故意设置错误 `HOSTNAME` 的容器中验证了所有 SDK 返回的实际主机名。

[题目](../../datasets/classeval/cangjie/prompts/48.cj)沿用原测试约定，仅对 `0.0.0.0` 返回本机名称。其他地址及非法输入返回 `None`，无需反向 DNS。Python 参考解与测试用例也已同步更新。此前题面中的外网域名示例与原测试要求不一致。由于模型输入变更，比较历史模型表现时应记录题库版本。
