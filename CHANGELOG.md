# Changelog

## v1.4.0

- 新增逐条收获反馈，分开记录新意、提醒是否帮助发现风险、本人确认的实际复用。
- 更新周报与离线成长页。旧版结论被替换时保留历史，不将反馈转移到新结论。
- 评价可更正、撤回和跨周补充。沿用已有问答上限，反馈不会新增开发事项。
- Explicit, revision-specific feedback with bilingual reports and evidence-backed reuse. No manual migration.

## v1.3.0

- 离线成长页按日期、类别和关键字筛选。可以回看原经验、验证结果、复用场景和本人心得。
- 中英文周报与项目级语言偏好。保留历史原文、旧验证状态和复盘草稿。
- 新增可运行的订单重试实验、合成示例、双语首页、回归检查和可复现安装包。
- Offline learning dashboard, bilingual reports, reproducible packaging and a runnable retry example. No database migration required.

## [v1.2.0](https://github.com/daijiazhou/dev-journal/releases/tag/v1.2.0) · 2026-12-23

[安装包](https://github.com/daijiazhou/dev-journal/releases/download/v1.2.0/dev-journal.zip) · [版本差异](https://github.com/daijiazhou/dev-journal/compare/v1.1.0...v1.2.0)

- 结合对话与开发产物提炼个人收获，按项目管理讲解偏好。
- 支持查询有效收获、关联复用证据和撤下被验证推翻的建议。

## [v1.1.0](https://github.com/daijiazhou/dev-journal/releases/tag/v1.1.0) · 2026-12-21

First public release · 首个公开发行版

- 为每个工作空间保存独立的开关、每日日志和待办。记录决定、预期、验证与后续更正。
- 通过最多三个问题整理心得，支持跨会话续答和跳过。
- 按需生成个人开发成长周报，支持项目独立查看、跨项目汇总及只读预览。
- 提供项目接入脚本、模拟报告、英文快速入门和临时知识库测试。

### Compatibility

Python 3.9+ with the standard library. The client must be able to run local scripts.
The journal and assessment prompts are in Chinese. Hook support depends on the client.
Repeated issues are grouped by normalized labels, not by semantic similarity.
