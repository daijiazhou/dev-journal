# Dev Journal · AI 协作开发日志

[![Tests](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml/badge.svg)](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/Python-3.9%2B-286994)](https://www.python.org/)
[![MIT](https://img.shields.io/badge/License-MIT-19775D)](LICENSE)

**简体中文** · [English](README_EN.md) · [下载 v1.1.0 安装包](https://github.com/daijiazhou/dev-journal/releases/download/v1.1.0/dev-journal.zip) · [成长报告示例](examples/weekly-growth.md)

**上周为什么选了这个方案？这周的测试证明它有效吗？** Dev Journal 让 AI 在完成任务时记下选择、预期和验证结果，遇到关键决定再用最多三个问题帮你复盘。日志保存在本机，每个工作空间单独开启。

## v1.2.0 · 本次开发收获

在已开启的项目里，AI 会结合你的追问、方案取舍和实际产物，在有新价值时提炼 1～3 条收获。每条都说明依据、原理、注意事项和下一次可执行的动作。AI 的建议与本人心得分别展示。周报将待验收事项和学习练习分开。

- 说“展开这次开发收获”或“我可以从这个功能学到什么”查看详情。
- 说“这个项目以后少讲幂等性的基础概念”或“恢复讲解幂等性”调整项目偏好。新风险仍会提示。
- 在项目日志目录的 daily 查看当日记录。脚本用 insights 查询有效建议。后续验证不符会撤下旧建议及依赖它的复用建议，保留历史。重新生成周报时按周末时点计算。
- 旧记录无需迁移。可要求 AI 按现有证据回顾，缺少的对话和验证不会自动补齐。

## 快速开始

在项目根目录运行以下命令，将技能安装到当前项目的 `.agents/skills/dev-journal/`。需要 Node.js 和 npx，运行日志脚本只需 Python 3.9 或更高版本。

```sh
npx skills add daijiazhou/dev-journal --skill dev-journal --agent codex --copy -y
```

也可以直接下载上面的 ZIP，解压后把含有 `SKILL.md` 的 `dev-journal/` 文件夹放到客户端的技能目录。安装后在项目会话里说：

> 使用 $dev-journal 开启当前工作空间的开发日志。

首次开启会写入本地开关和项目提示规则。开启后可在同一目录的新对话中沿用。自动执行取决于客户端能否读取规则和运行 Python。安装不会自动开启记录。

| 想做什么 | 对 AI 说 |
| --- | --- |
| 查历史 | 上次为什么改了缓存策略？后来验证了吗？ |
| 记录心得 | 带我复盘刚才的修复。 |
| 暂缓或退出 | 稍后再聊 / 继续复盘 / 跳过这次心得。 |
| 控制记录 | 暂停开发日志 / 恢复开发日志 / 关闭开发日志。 |
| 生成周报 | 生成本周个人开发成长报告。 |



## 一次复盘示例

> **AI** 这次为什么决定先查前端缓存？  
> **开发者** 接口已经返回新值，页面还显示旧值。  
> **心得** 先对照接口响应和页面显示，再决定从哪一层排查。缓存是否为根因还需验证。

普通工作静默记录。关键决策、模块完成、问题复现或验证推翻预期时，AI 可主动提问。也可以直接说“带我复盘”。回答足够就结束，不按开发对话次数触发。

## 个人开发成长报告 · v1.1.0

对话中直接说 **“生成本周个人开发成长报告”**。也可以说“只预览上周的成长报告”或“汇总所有项目本周的成长报告”。报告按需生成，不自动定时推送。

报告区分开发成果和待验证事项，整理技术学习、反复出现的问题、被实测推翻的预期、AI 协作变化、返工原因、可复用经验，最后提供最多三条学习建议。每项附来源日期和编号。对于缺少证据的项目会说明缺口。

周一到周日为一周，文件以周一日期命名。项目报告放在 `projects/<项目标识>/reports/`，跨项目报告放在知识库根目录的 `reports/`。同一周重新生成会更新同一文件。只预览、工作空间未开启或暂停时不保存。没有日志时不生成空文件。报告不占用心得问答次数。

[查看虚构的成长报告示例](examples/weekly-growth.md)

## 存储和隐私

默认存储在 `~/Documents/DevJournal/`。通过环境变量 `DEV_JOURNAL_HOME` 可指定绝对路径。每个工作空间独立开关，按解析后的路径区分项目，移动目录会改变标识。

- `index.md` 提供项目索引，`projects/<项目标识>/` 下分开保存每日记录、问答复盘和待办。
- `history.sqlite3` 保存记录和草稿。备份时请保留整个知识库，勿将个人日志和数据库提交到公开仓库。
- `knowledge/` 保存经确认的通用经验。脚本不主动上传数据。AI 客户端读取的内容受相应客户端和模型服务的数据设置影响。

## 客户端与限制

技能需要客户端能够读取 SKILL.md、执行 Python 并访问本地知识库。开启项目规则会引用本机路径，请在提交前检查项目配置。自动触发依赖客户端加载规则，脚本本身不在后台监听。

| 客户端 | 支持范围 |
| --- | --- |
| Codex | 提供项目规则及可选的 UserPromptSubmit 钩子 |
| WorkBuddy AI | 提供技能目录和项目提示文本，可能需要手动加入项目指令 |
| Claude Code、Cursor | 提供适配脚本，尚未完成客户端端到端验证 |

[技能规则](dev-journal/SKILL.md) · [脚本用法与数据格式](dev-journal/references/usage.md)

## 参与改进

参见 [贡献指南](CONTRIBUTING.md) 和 [更新日志](CHANGELOG.md)。欢迎用虚构数据提交可复现的问题。

[MIT License](LICENSE) · Copyright © 2026 daijiazhou
