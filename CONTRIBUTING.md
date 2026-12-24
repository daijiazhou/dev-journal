# 参与改进 · Contributing

欢迎用中文或英文参与。We welcome issues and pull requests in Chinese or English.

## Feedback

[查看已有讨论](https://github.com/daijiazhou/dev-journal/issues) · [报告问题或建议功能](https://github.com/daijiazhou/dev-journal/issues/new?template=feedback.md)

**请只用虚构数据。** 不要上传真实对话、日志、数据库、项目路径、凭据或包含个人信息的截图。Use synthetic data only. Never post real conversations, vaults, credentials, project paths or private screenshots.

| 反馈类型 / Type | 最有帮助的信息 / What helps |
| --- | --- |
| 没有记录 / Missing entry | 客户端、版本、工作空间是否改变、开关状态和复现步骤 / Client, version, workspace changes, switch state and steps |
| 收获空泛 / Generic advice | 一句虚构需求、实际产物、AI 的回答和你想学到的判断 / A fictional goal, result, response and decision you wanted help with |
| 结论不实 / Unsupported claim | 哪些证据可见，哪句话超出了证据 / Available evidence and the unsupported claim |
| 功能建议 / Feature | 使用场景、希望改变的行为、一个验收例子 / Scenario, desired behavior and one acceptance example |

例如，AI 写了重试代码但只跑过单测。它说“你已掌握幂等性”。更有帮助的收获是说明为什么超时不能证明写入失败，并给出区分重试与再次下单的测试。

## Local checks

从仓库根目录运行全部三组测试。Run all three suites from the repository root with Python 3.9+ and the standard library.

```sh
python3 test_journal.py
python3 test_growth.py
python3 test_insights.py
python3 test_features.py
```

每组测试都使用独立临时知识库。手动测试请使用空工作空间，并把 `DEV_JOURNAL_HOME` 设为独立目录的绝对路径。不要提交自动生成的本机规则或钩子。

The tests use temporary vaults. For manual checks use a disposable workspace and set `DEV_JOURNAL_HOME` to an absolute path outside your personal vault. Keep generated rules and hooks out of commits.

## Pull requests

1. 从 `main` 创建分支，说明用户能观察到的变化。Start from `main` and describe what changes for users.
2. 修改逻辑时补充成功和失败用例。更改安装方式或命令时同步两份 README。Test success and failure paths. Update both READMEs when setup or commands change.
3. 说明旧数据兼容性、测试结果和未验证的客户端。Distinguish CLI checks from real client sessions and explain any impact on existing records.
4. 保留首次手动开启、项目隔离、暂停与禁记、每次心得最多三问等约束。Preserve workspace opt-in, isolation, pause and no-log behavior, and the three-question limit.

## Release checklist

- 在准备发布的提交上检查三组测试。用虚构数据复核示例。Verify CI on the target commit and use synthetic examples.
- 确认更新日志的版本、日期和标签。两个首页都应链接最新稳定版。Check release dates, tags and stable download links in both READMEs.
- 安装包只包含技能目录和 MIT 许可证。下载发布附件并与本地包比对。Package only the skill and MIT license. Compare the downloaded ZIP with the tested artifact.

[路线图与发布检查 / Roadmap and release checks](ROADMAP.md) · [评审用例 / Evaluation cases](examples/README.md)
