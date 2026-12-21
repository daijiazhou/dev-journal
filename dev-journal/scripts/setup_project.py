"""Generate local activation files without replacing existing project settings."""
from pathlib import Path
import argparse
import json
import shlex
import sys

p=argparse.ArgumentParser()
p.add_argument("platform",choices=["codex","claude","cursor","workbuddy"])
p.add_argument("root",type=Path)
p.add_argument("--rule-only",action="store_true")
args=p.parse_args()
folder=args.root.resolve()
if not folder.is_dir():
    sys.exit("项目目录不存在")
skill=Path(__file__).resolve().parents[1]
command=shlex.join([sys.executable,str(skill/"scripts/journal.py"),"hook"])
prompt={"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":command}]}]}}
cursor={"version":1,"hooks":{"stop":[{"command":command}]}}
rule=f"""<!-- dev-journal:start -->
## 开发日志
每次新对话遇到实质研发任务，先用 `python3 "{skill}/scripts/journal.py" --root "本次工作空间实际根目录" status` 检查状态。仅 active 为 true 时自动执行 `{skill}/SKILL.md`，无需再次询问。未开启或暂停时静默跳过。仅用户明确要求开启当前工作空间时按技能执行 enable。遵守只读和不记录要求。
<!-- dev-journal:end -->
"""
rules={"codex":"AGENTS.md","claude":"CLAUDE.md","cursor":".cursor/rules/dev-journal.mdc","workbuddy":"dev-journal-rule.md"}
hooks={"codex":(".codex/hooks.json",prompt),"claude":(".claude/settings.local.json",prompt),"cursor":(".cursor/hooks.json",cursor)}
if args.platform=="cursor":
    rule="---\ndescription: 开发日志与决策复盘\nalwaysApply: true\n---\n"+rule

def create(name,content):
    path=folder/name
    if not path.resolve().is_relative_to(folder):
        sys.exit("目标超出项目目录")
    if path.exists():
        old=path.read_text(encoding="utf8")
        if content.strip() in old:
            print("已存在",name)
            return
        if args.rule_only and args.platform in ("codex","claude"):
            start="<!-- dev-journal:start -->"
            end="<!-- dev-journal:end -->"
            if start in old or end in old:
                if old.count(start)!=1 or old.count(end)!=1 or old.index(end)<old.index(start):
                    sys.exit("已有日志规则标记不完整")
                new=old[:old.index(start)]+content.rstrip()+old[old.index(end)+len(end):]
            else:
                new=old+"\n\n"+content
            path.write_text(new,encoding="utf8")
            print("已合并日志规则",name)
            return
        print("保留现有配置，请合并以下内容",name,content,sep="\n")
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf8") as f:
        f.write(content)
    print("已创建",name)

create(rules[args.platform],rule)
if args.platform=="workbuddy":
    print("请把生成的规则加入 WorkBuddy 项目指令，或在会话中显式引用。")
elif not args.rule_only:
    name,obj=hooks[args.platform]
    create(name,json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
