# 操作与示例

命令格式为 `python3 "/技能目录/scripts/journal.py" --root "/工作空间目录" 子命令`。固定传入当前对话打开的工作空间根目录，省略时使用当前工作目录。路径解析后决定工作空间身份。首次经用户明确要求执行 `--platform codex enable`，仅需保存开关且已有规则时可单用 enable。status 返回 enabled、paused、active。关闭用 disable，暂停和恢复用 pause、resume。写入时用带单引号的 heredoc 或标准输入传 JSON。

开发收获字段与查询见[提炼与复用示例](insights.md)。

## 一次决策和后续验证（虚构）

```sh
python3 "/技能目录/scripts/journal.py" --root "/项目目录" add <<'JSON'
{"key":"t1-filter","topic":"评测口径","what":"试用最终答案字段评分","why":"澄清问题也会列出候选词，全文命中容易误判。只读最终字段可能漏掉自由回答。","expect":"减少澄清被算成命中的情况","check":"对照人工标注复查澄清和自由回答两组","actual":"只确认了解析器可运行","state":"待验证","open":"抽样复核","event":"评分规则变更","ai":"此前直接采用全文匹配，未检查误命中。"}
JSON
```

add 必填 key、what、why、expect、check、actual。可选 topic、event、open、risk、lesson、ai、growth、state、evidence。state 取待验证、符合、部分符合、不符，后三种需要 evidence。拿返回的 id 作为 ref。相同 key 内容冲突时先查 list，不能通过不断换 key 制造重复记录。

```json
{"key":"t3-check1","ref":1,"state":"部分符合","actual":"澄清样例已正确排除，自由回答仍有漏判","evidence":"用例 C1、F2 的人工对照","open":"为自由回答加独立评判","lesson":"先区分回答类型，再判断命中"}
```

上例传给 verify。每次更新重述剩余待办，省略 open 表示该条无剩余行动项。open 展示最新状态。search 支持多个词，任一命中，联查验证历史。list 接受 YYYY-MM-DD 或 YYYY-MM 前缀。跨月按月取出再按周一到周日筛选。时间按运行机器本地时区。

## 复盘和原则

review 返回待讨论的事件、关联记录、验证、待办和 draft。没有新事件也能主动发起心得问答。先传以下对象给 ask，用当前 latest 和新的唯一 key，保存后向用户提出 question。latest 是日志快照标识。

```json
{"key":"reflection-filter","latest":3,"question":"这次改评分规则，你最想避免哪类误判？"}
```

后续从 review 的 draft 取 key 和当前 question，原样传回。每次心得最多 3 问，包含首问。用户回答清楚时直接 finish。仅在需要追问且 can_followup 为 true 时用 followup。第三问回答后用 finish 归档。下列为虚构的连续示例，不要在未收到真实回答时执行。

```json
{"key":"reflection-filter","question":"这次改评分规则，你最想避免哪类误判？","answer":"我不想把澄清时提到的候选项当成结果。","next":"下次会加什么测试来防止误判？"}
```

收到追问的回答后，向 finish 传入当前问题、回答和简短心得。脚本自动合并之前的问答，生成项目 reviews 文件。

```json
{"key":"reflection-filter","question":"下次会加什么测试来防止误判？","answer":"专门放一条只有澄清问题提到目标词的样例。","summary":"区分候选项与最终答案，加入仅澄清消息命中目标词的反例。效果待回测。"}
```

用户跳过时将当前 key、question 传给 skip。暂缓时不写入任何命令。每个项目同一时间只保留一个未完成的问答草稿。日志事件和心得独立保存。

经用户确认，用 learn 保存跨项目原则。修正时加 supersedes 填旧原则 ID，检索时用旧 ID 搜更正，优先采用有证据的新版。

```json
{"principle":"把澄清和最终回答分别评分","scope":"可区分消息类型的问答评测","exception":"自由回答需要语义复核","source":"评测练习 2026-12-21 #1 #3"}
```

所有项目统一存入 ~/Documents/DevJournal，可通过 DEV_JOURNAL_HOME 为所有客户端指定相同的绝对路径。history.sqlite3 是统一的原始数据，总 index.md 链接各项目。每个项目在 projects/<project_tag>/ 下独立生成 daily/YYYY-MM-DD.md、reviews/ 和含待办的 index.md。knowledge 下按 ID 存放已确认原则。不要手改副本来更正结论。项目目录不保存日志。移动或重命名项目会改变标签。跨工具需指向同一实际根目录和知识库。

list 和 search 限当前项目，search 另查长期经验。全库回顾用 all 加日期前缀，全库关键词检索用 find。关键词检索返回最近更新的 12 组命中和关联验证。verify 可以填 event，结果为“不符”会列入候选复盘事件。

## 生成个人开发成长报告

用 report 生成本地自然周 Markdown。--week 传周内任意日期，--all-projects 显式跨项目，--preview 只预览。默认命令示例：

```sh
python3 "/技能目录/scripts/journal.py" --root "/工作空间目录" report
python3 "/技能目录/scripts/journal.py" --root "/工作空间目录" report --week 2026-12-31 --preview
python3 "/技能目录/scripts/journal.py" --root "/工作空间目录" report --all-projects
```

日志写入 add 和 verify 支持可选字段 issue（问题）、rework（返工原因）、growth（学习证据）、ai_change（协作前后变化）、study（练习）和 lesson（可复用经验）。重复项按忽略大小写、合并空白后的相同标签和不同原始工作编号归组。旧记录中缺少这些字段时不推断。协作历史优先比较同项目同主题的 ai 字段。报告不改变待问问题、有效事件或问答草稿。

## 离线成长页与语言 / Offline and bilingual reports

下列子命令放在脚本路径和工作空间根目录之后。These are subcommands of `python3 dev-journal/scripts/journal.py --root "$PWD"`.

| 命令 / Command | 用途 / Behavior |
|---|---|
| `dashboard` | 最近 28 个本地自然日的离线预览，不保存。Preview only. |
| `dashboard --until 2026-12-24 --days 30 --save` | 按指定截止日保存 30 天的 HTML 快照。Use 1–366 days. |
| `dashboard --all-projects --lang en --preview` | 明确要求跨项目时使用。All projects, English labels, no file. |
| `language en` / `language zh` | 已开启的项目长期偏好。Persistent preference for this workspace. |
| `report --lang en --preview` | 一次英文周报。One report only. Source text stays unchanged. |

报告保存在相应 reports 目录。同一日期、天数及语言会覆盖同名快照。搜索、类别和起始日只过滤列表，概览保留完整区间。旧 HTML 不会自行刷新，验证变更后重新生成。只读取当前项目，除非用户指定跨项目。未启用时可按用户请求只读查询。HTML 含原始项目内容，不能直接对外分享。

For a new workspace, ask “Use $dev-journal to enable logging here.” Try “Show one lesson from this fix and where it could fail.” For a reflection, ask “Which check would distinguish a retry from a second purchase?” Only record the actual answer. A saved English report uses a separate filename. Language changes do not translate private history or reset the three-question limit.
