# SDK 兼容性

[← 首页](../../README_zh.md) · [English](./README.md) · [实验结果](../README_zh.md) · [复现](../../docs/evaluation_zh.md#比对所有版本)

## 2.1.0 发布验证

在 Linux x86-64 上，HTTP 沙箱与 Harbor 验证器分别使用 11 个 SDK 及配套的 stdx 运行参考解。每个 SDK 执行 590 组测试，两种方式各自执行的 **6,490 组测试**均通过。[模型成绩](../README_zh.md#首次通过率)仍来自论文中使用 SDK 1.0.0 的实验。

- [HTTP 与 Harbor 一致性报告](./alignment.md)分别说明批量验证和 Harbor CLI 抽查的范围。
- [编译警告](./alignment.md#编译警告)按 SDK 统计出现警告的测试组数。
- [逐版本统计表](./alignment.csv)列出 SDK 与 stdx 的版本组合、题量和各类警告的次数。

## 早期标准库评测

2026 年 12 月 16 日，[HTTP 评测脚本](../../tools/evaluate_versions.py)使用[官方下载列表](https://cangjie-lang.cn/download/1.2.1)中从 1.0.0 到 1.2.1 的 11 个非 Beta 版 SDK，逐一评测 164 道 HumanEval 和 84 道 ClassEval 的参考解。每个 SDK 仅使用自带的标准库运行 590 组测试。评测并发数为 28，每组限时 600 秒。脚本核对响应头中的 SDK 版本、测试组数、退出码和评测结果。

[逐版本汇总](./summary.csv) · [逐题记录及首次失败情况](./tasks.csv) · [构建选项](../../docs/docker_zh.md#从源码构建)

首次评测通过了 6,490 组测试中的 6,485 组。其余 5 组均涉及两道题参考解中的随机采样。

- [ClassEval 12](../../datasets/classeval/cangjie/solutions/12.cj) 在洗牌时可能选中下标 52，超出 52 张牌的有效范围。修正后，每次交换只从下标 0 到当前位置之间选取一张牌。
- [ClassEval 58](../../datasets/classeval/cangjie/solutions/58.cj) 可能重复选中同一个格子。修正后采用无放回采样，棋盘填满后即停止，即使请求数量超过棋盘容量也能结束。

评分测试保持不变。[第 12 题的初始代码](../../datasets/classeval/cangjie/prompts/12.cj)同步修正了洗牌逻辑，[第 58 题的 Python 参考解](../../datasets/classeval/python/solutions/58.py)也改为无放回采样。两道题共 9 组测试，在全部 11 个 SDK 上复测，99 组均通过。最终统计合并了这两道题的复测结果与其余 246 道题的首次结果。每个 SDK 还分别通过了 1,000 次牌数检查和 1,000 次棋盘计数检查。

以下抽查单独统计。每个 SDK 上，Harbor 的 `oracle` 在 HumanEval 11 和 ClassEval 0 上均获得 1 分。另一个 HTTP 镜像为各 SDK 安装了[对应版本的 stdx](../../docker/stdx/versions.json)。所有组合均通过 JSON 解析示例、HumanEval 11 以及 ClassEval 12 和 58。这些抽查只覆盖部分 stdx 功能，未重新计算模型成绩。
