![Dev Journal](examples/banner-zh.svg)

# Dev Journal · AI 协作开发日志

[![Tests](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml/badge.svg)](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/Python-3.9%2B-286994)](https://www.python.org/)
[![MIT](https://img.shields.io/badge/License-MIT-19775D)](LICENSE)

**简体中文** · [English](README_EN.md) · [下载最新稳定版](https://github.com/daijiazhou/dev-journal/releases/latest/download/dev-journal.zip) · [版本记录](https://github.com/daijiazhou/dev-journal/releases) · [成长报告示例](examples/weekly-growth.md)

**功能做完了，下次你能独立做出什么判断？** Dev Journal 是一个本地开发日志技能。它把你与 AI 的关键取舍、交付结果和后续验证关联起来。有新学习价值时，AI 会提炼 1～3 条收获。

> **示例 · 订单提交超时**
>
> 你追问「服务端已经保存，手机却没收到响应怎么办？」
>
> **可以学到**　超时只说明客户端没等到结果。重试时沿用同一个操作标识，服务端才能识别这次重试。
>
> **需要注意**　按订单内容去重可能误拦两笔真实订单。
>
> **下次验收**　同一笔操作重试应只生成一单。再主动新建相同内容的订单，应能生成第二单。

[查看这条收获如何记录](dev-journal/references/insights.md) · [反馈收获质量](CONTRIBUTING.md#feedback)

## 这条收获对你有用吗？

你可以直接说“幂等性我早就知道，但你提醒我测第二笔购买，我才发现系统会误拦新订单。”同一条收获能同时记录为**已知**和**提醒有用**。如果后来在退款验收中确实用了它，还能关联新的产物。AI 不会把沉默、测试通过或自己的建议当作你的认可。

说“最近四周，哪些提醒真的帮我发现了问题？”查看本人反馈和来源。可更正或撤回，既有复盘仍最多三问。数据保存在本地知识库的 history.sqlite3，个人反馈不会提交到 GitHub。查看[详细规则和命令](dev-journal/references/insights.md#feedback)。

## 从订单到退款，试试这条经验

[20 秒概览](examples/overview.mp4) · [60 秒讲解](examples/walkthrough.mp4) · [六个场景和两组反例](examples/README.md) · [路线图与兼容性](ROADMAP.md)

下载源码，在仓库根目录运行 `python3 demo.py demo.html`。打开生成的 HTML，选择「实际复用」。从退款验收 #3 可以查回原订单 #1，看到顺序重试的测试范围和仍待验证的并发问题。示例使用虚构数据和临时知识库，运行不需要安装技能。

![深色离线成长页，展示退款复用订单经验的依据](examples/dashboard-zh.png)

开启后可说「看看最近四周我复用了哪些经验」只读预览，或「保存最近 30 天的离线成长页」。页面可按主题、编号、类别和日期筛选。默认只查当前项目。快照包含项目内容，请留在本地。可临时要求英文输出，或说「将本项目的开发日志语言设置为英文」。历史原文和复盘草稿保持不变。

## 快速开始

在项目根目录运行以下命令，将技能安装到当前项目的 `.agents/skills/dev-journal/`。需要 Node.js 和 npx，运行日志脚本只需 Python 3.9 或更高版本。

```sh
npx skills add daijiazhou/dev-journal --skill dev-journal --agent codex --copy -y
```

也可以直接下载上面的 ZIP，解压后把含有 `SKILL.md` 的 `dev-journal/` 文件夹放到客户端的技能目录。安装后，可在需要记录的项目中说以下这句话。

> 使用 $dev-journal 开启当前工作空间的开发日志。

首次开启会写入本地开关和项目提示规则。开启后可在同一目录的新对话中沿用。自动执行取决于客户端能否读取规则和运行 Python。安装不会自动开启记录。

## 验证安装与升级

用上面的命令安装后，在项目根目录运行以下只读检查。手动安装时请替换脚本路径。

```sh
python3 -B .agents/skills/dev-journal/scripts/journal.py --root "$PWD" status
```

- 首次安装看到 `enabled: false` 属正常情况。明确开启后，核对 `active: true` 和 `root`。若 `paused: true`，可说“恢复开发日志”。
- 在同一目录新建对话，完成一次有实际结果的任务，再问“刚才记录了什么？请给出日志编号和依据”。若没有记录，检查客户端是否加载了项目规则、允许执行 Python，以及规则中的路径是否仍然有效。
- 升级前备份知识库，将完整技能目录更新到原位置。v1.4.0 无需手动迁移旧日志。若移动了技能，检查项目规则中的旧路径。不要公开粘贴带有私人路径的状态输出。

## 常用对话

| 想做什么 | 对 AI 说 |
| --- | --- |
| 展开收获 | 这次我能学到什么？哪些场景不适用？ |
| 调整偏好 | 这个项目以后少讲幂等性基础。 / 恢复讲解幂等性。 |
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

## 个人开发成长报告

对话中直接说 **“生成本周个人开发成长报告”**。也可以说“只预览上周的成长报告”或“汇总所有项目本周的成长报告”。报告按需生成，不自动定时推送。

后续验证推翻结论时，当前收获会撤下旧建议及依赖它的复用建议，保留原始记录。周报按周末时点计算，分别展示 AI 建议、本人心得和实际复用。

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
