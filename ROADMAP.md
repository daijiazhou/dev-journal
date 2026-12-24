# Dev Journal · 公开路线图

[反馈入口](https://github.com/daijiazhou/dev-journal/issues/new?template=feedback.md) · [公开问题](https://github.com/daijiazhou/dev-journal/issues) · [评审样例](examples/README.md)

| 方向 | 状态 | 验收条件和依赖 |
|---|---|---|
| 首次体验 | 已实现 | 双语首页、离线订单实验、两段合成示例讲解。真实客户端录屏待验证 |
| 成长视图 | 已实现 | 默认分项目，追溯原记录，按截止日处理撤回。筛选不改变概览 |
| 中英文 | 已实现 | 项目语言可被单次指定覆盖，原始内容和三问限制保留 |
| 打包 | 已实现 | 固定清单、解包验证、可复现构建。工作流默认演练，维护者决定是否发布草稿 |
| 客户端实测 | 待验证 | 优先 Codex、WorkBuddy AI，再扩展 Claude Code、Cursor |
| 收获质量 | 待试用 | 以 v1.2.0 为基线，逐例对照 14 个输入。至少三位试用者能独立找到原依据，再评估改动 |

按安装、触发、收获质量、隐私、显示和建议分类。先复现和标明影响，再关联真实 Issue 和修复版本。优先处理跨项目泄漏、记录丢失和错误归因。不接受含真实日志的反馈。

## 兼容性与升级

本地测试覆盖 macOS、Python 3.14、离线 Chrome 中英文页面（320、375、1260 像素）及 CLI 开关、草稿、旧字段和跨周引用。浏览器测试是桌面模拟宽度。自动加载能力须在独立客户端另验。

| 客户端 | 接入方式 | 当前证据 |
|---|---|---|
| Codex | AGENTS.md | 本地规则文件与 CLI 已测，新会话端到端待测 |
| WorkBuddy AI | 按 setup 提示添加规则 | 尚未实测规则加载 |
| Claude Code | CLAUDE.md | 缺少实测环境 |
| Cursor | 项目规则 | 缺少实测环境 |

验证时记录系统和客户端版本。在空目录先查状态，再手动开启。完成订单测试后新建会话，检查是否自动取回依据。切换同名目录确认隔离。暂停后尝试写入，恢复后跨会话继续问答，再关闭并只读查看历史。明确区分手动调用与自动执行。

升级前备份整个知识库和技能。将新目录放回原位置，检查 status、未完成问答和只读报告。保留数据库、项目目录和原始记录。遇到问题先退回原技能，再用副本排查，不覆盖已有数据。分享时仅用虚构样本。

## Release checklist

Run all four test scripts in CONTRIBUTING.md. Build twice in fresh directories with `python3 package.py /path/to/dev-journal.zip` and compare SHA-256 values. The ZIP contains the skill and license only. Run the Release workflow on main with a new version and draft creation off. Review the checksum, exact commit, tests and changelog before requesting a draft. Check the downloaded attachment before publishing manually. Never overwrite an existing tag or asset.
