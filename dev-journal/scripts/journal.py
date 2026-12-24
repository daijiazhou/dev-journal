#!/usr/bin/env python3
"""Local journal. Python 3.9+, no external packages."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import subprocess
import uuid
import growth
import impact

MAX_QUESTIONS = 3

def can_followup(draft):
    return bool(draft.get("question")) and len(draft["dialogue"]) + 1 < MAX_QUESTIONS

def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")

def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        f.write(content)
    os.replace(f.name, path)

def require(data, *keys):
    for key in keys:
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError("缺少文本字段 " + key)

def read_input():
    obj = json.load(sys.stdin)
    if not isinstance(obj, dict):
        raise ValueError("需要 JSON 对象")
    return obj

def vault():
    folder = Path(os.environ.get("DEV_JOURNAL_HOME", "~/Documents/DevJournal")).expanduser()
    if not folder.is_absolute():
        raise ValueError("DEV_JOURNAL_HOME 必须为绝对路径")
    return folder

def project_id(root):
    return uuid.uuid5(uuid.NAMESPACE_URL,root.as_uri()).hex

def pause_file(root):
    return vault()/"paused"/project_id(root)

def enabled_file(root):
    return vault()/"enabled"/project_id(root)

def active(root):
    return enabled_file(root).is_file() and not pause_file(root).exists()

def hook():
    event = read_input()
    roots = event.get("workspace_roots") or []
    location = roots[0] if len(roots)==1 else event.get("cwd")
    if not location or not Path(location).is_absolute():
        return {}
    root = Path(location).resolve()
    if not active(root):
        return {}
    if event.get("hook_event_name")=="stop":
        if event.get("status")!="completed" or event.get("loop_count")!=0:
            return {}
        db = vault()/"history.sqlite3"
        if db.exists():
            with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as con:
                rows = [json.loads(r[0]) for r in con.execute("SELECT data FROM entries WHERE project=? ORDER BY id",(project_id(root),))]
                if status(rows,read_draft(con,project_id(root)))["due"]:
                    return {"followup_message":"按 dev-journal 检查新事件，已展示收获时不重复。仅有值得深究的判断时提一问。"}
        return {}
    if event.get("hook_event_name") != "UserPromptSubmit":
        return {}
    tip = ("按 dev-journal 记录实质研发工作。结合对话与实际产物提炼学习收获、边界与下次动作。有价值才展示，按需提一问。"
           "跳过只读任务、闲聊与简单查询。不要保存原始对话。")
    return {"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":tip}}

labels = {"what":"工作","why":"依据与取舍","expect":"预期","check":"验证方式","actual":"实际结果",
          "issue":"问题现象","rework":"返工原因","ai_change":"协作前后对照","study":"学习计划",
          "open":"待办","risk":"风险","lesson":"经验","ai":"协作反思","growth":"学习观察",
          "topic":"主题","event":"事件","ref":"关联","state":"验证状态","evidence":"证据","summary":"复盘",
          "principle":"原则","scope":"适用条件","exception":"反例","source":"来源","supersedes":"替代旧原则"}

def render(rows):
    output = []
    for row in rows:
        tag = row.get("project","个人库")
        output.append(f"## {tag} · {row['id']} · {row['time']} · {row['kind']}\n")
        for item in row.get("insights", []):
            output.append("**开发收获 · AI 提炼**  "+growth.describe(item)+"\n")
        for pair in row.get("dialogue",[]):
            output.append(f"**AI 问**  {pair['question']}\n\n**我的回答**  {pair['answer']}\n")
        output.extend(f"**{v}**  {row[k]}\n" for k,v in labels.items() if row.get(k))
    return "\n".join(output)

def clean(data, keys):
    return {k:v.strip() for k,v in data.items() if k in keys and isinstance(v,str) and v.strip()}

def search(rows, terms):
    return [r for r in rows if any(t.casefold() in render([r]).casefold() for t in terms)]

def library_path():
    return vault()/"knowledge"

def library(action, terms):
    folder = library_path()
    if action == "learn":
        data = clean(read_input(), ["principle","scope","exception","source","supersedes","topic"])
        require(data,"principle","scope","exception","source")
        folder.mkdir(parents=True, exist_ok=True)
        item = dict(data,id=uuid.uuid4().hex[:16],time=now(),kind="经验")
        save(folder/(item["id"]+".md"),render([item]))
        return item
    matches = []
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        if not re.fullmatch(r"[0-9a-f]{16}",path.stem) or path.is_symlink():
            continue
        s = path.read_text(encoding="utf-8")
        if any(t.casefold() in s.casefold() for t in terms):
            matches.append(s)
    return matches[-10:]

def read_draft(con, pid):
    if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='drafts'").fetchone():
        return {}
    row = con.execute("SELECT data FROM drafts WHERE project=?",(pid,)).fetchone()
    return json.loads(row[0]) if row else {}

def status(rows, draft=None):
    draft = draft or {}
    last = max((r.get("through",0) for r in rows if r["kind"]=="复盘"),default=0)
    last = max(last,draft.get("dismissed",0))
    events = [r["id"] for r in rows if r.get("event") and r["id"]>last]
    return dict(events=events,due=bool(events) and not draft.get("question"),
                pending=draft.get("question"),can_followup=can_followup(draft),
                latest=rows[-1]["id"] if rows else 0)

def interview(con,pid,rows,cmd,draft):
    data=read_input()
    require(data,"key")
    key=data["key"].strip()
    if any(r["key"]==key for r in rows):
        raise ValueError("操作标识已使用，请查看已归档内容")
    if not draft.get("question") and cmd=="ask":
        require(data,"question")
        if data.get("latest")!=status(rows)["latest"]:
            raise ValueError("已新增日志，请重新读取 review")
        draft=dict(key=key,question=data["question"].strip(),through=data["latest"],dialogue=[],
                   dismissed=draft.get("dismissed",0))
    elif not draft.get("question") or key!=draft["key"] or data.get("question")!=draft["question"]:
        raise ValueError("问题已变化，请读取 review 核对当前问题")
    elif cmd=="skip":
        draft=dict(dismissed=draft["through"])
    elif cmd=="followup":
        if not can_followup(draft):
            raise ValueError(f"本次心得最多 {MAX_QUESTIONS} 问，请用 finish 保存当前回答与心得")
        require(data,"answer","next")
        if data["next"].strip()==draft["question"]:
            raise ValueError("追问不能重复")
        draft["dialogue"].append(dict(question=draft["question"],answer=data["answer"].strip()))
        draft["question"]=data["next"].strip()
    elif cmd=="finish":
        require(data,"answer","summary")
        pair=dict(question=draft["question"],answer=data["answer"].strip())
        rows.append(dict(key=key,time=now(),kind="复盘",through=draft["through"],
                         dialogue=draft["dialogue"]+[pair],summary=data["summary"].strip()))
        draft={}
    elif cmd!="ask":
        raise ValueError("未知问答操作")
    con.execute("CREATE TABLE IF NOT EXISTS drafts (project TEXT PRIMARY KEY, data TEXT NOT NULL)")
    con.execute("INSERT OR REPLACE INTO drafts VALUES (?,?)",(pid,json.dumps(draft,ensure_ascii=False)))
    # The caller assigns the database ID before computing the final status.
    return ({} if cmd=="finish" else status(rows,draft)),draft

def view(rows, folder):
    if not rows:
        return
    from urllib.parse import quote
    groups = {}
    for row in rows:
        groups.setdefault(row["project"],[]).append(row)
    index = ["# 个人开发知识库","", "[长期经验](knowledge/) · [跨项目成长报告](reports/)","", "## 项目进度",""]
    for name, entries in groups.items():
        label = name.replace("[","［").replace("]","］").replace("\n"," ")
        project = folder/"projects"/name
        progress = "最后更新 " + entries[-1]["time"][:10]
        index.append(f"- [{label}](projects/{quote(name, safe='@')}/index.md) · {progress}")
        if name != rows[-1]["project"] and (project/"index.md").exists():
            continue
        (project/"reports").mkdir(parents=True,exist_ok=True)
        page = [f"# {label}", "", progress, "", "[个人开发成长报告](reports/)", "", "## 每日日志", ""]
        days = {}
        reviews = []
        for entry in entries:
            day = entry["time"][:10]
            days.setdefault(day,[]).append(entry)
            if entry["kind"]=="复盘":
                filename = f"{day}-{entry['id']}.md"
                path = project/"reviews"/filename
                if not path.exists():
                    save(path,render([entry]))
                reviews.append(f"- [{day} · #{entry['id']}](reviews/{filename})")
        for day, items in sorted(days.items(),reverse=True):
            path = project/"daily"/(day+".md")
            if day == entries[-1]["time"][:10] or not path.exists():
                save(path,f"# {label} · {day}\n\n"+render(items))
            page.append(f"- [{day}](daily/{day}.md)")
        page.extend(["","## 阶段复盘","",*reversed(reviews),"","## 待验证与待办","",render(unresolved(entries))])
        save(project/"index.md","\n".join(page))
    save(folder/"index.md","\n".join(index))

def unresolved(rows):
    updates = {r["ref"]:r for r in rows if r["kind"]=="验证"}
    return [updates.get(r["id"],r) for r in rows if r["kind"]=="记录" and
            (updates.get(r["id"],r).get("open") or updates.get(r["id"],r).get("state","待验证")=="待验证")]

def read_insights(data, rows, entry):
    items=data["insights"]
    if not isinstance(items,list) or not 1<=len(items)<=3:
        raise ValueError("每项工作提供 1 至 3 条收获，无新收获请省略 insights")
    fields=("topic","basis","learn","caution","next")
    result=[]
    for raw in items:
        if not isinstance(raw,dict):
            raise ValueError("收获必须是对象")
        require(raw,*fields)
        item=clean(raw,fields)
        if any(growth.topic_key(i["topic"])==growth.topic_key(item["topic"]) for i in result):
            raise ValueError("请合并同主题收获")
        if "reuse" in raw:
            ref=raw["reuse"]
            source=next((a["source"] for a in growth.current(rows)
                         if a["ref"]==ref and growth.topic_key(a["topic"])==growth.topic_key(item["topic"])),None)
            if type(ref) is not int or ref==entry.get("ref") or source is None:
                raise ValueError("复用须关联本项目另一事项的有效同主题收获")
            require(raw,"application")
            item.update(reuse=ref,reuse_source=source,application=raw["application"].strip())
        result.append(item)
    return result

def action(args, rows, draft=None):
    cmd = args.command
    s = status(rows,draft)
    if cmd=="all":
        return [r for r in rows if not args.terms or r["time"].startswith(args.terms[0])]
    if cmd=="status":
        return s
    if cmd=="insights":
        items=growth.current(rows)
        return [a for a in items if not args.terms or any(
            t==f"#{a['ref']}" or (not t.startswith("#") and t.casefold() in growth.describe(a).casefold())
            for t in args.terms)]
    if cmd=="open":
        return unresolved(rows)
    if cmd in ("search","find"):
        if not args.terms:
            raise ValueError("请给出检索词")
        local = search(rows,args.terms)
        links = {x.get("ref",x["id"]) for x in local}
        recent = list(dict.fromkeys(x.get("ref",x["id"]) for x in reversed(rows) if x.get("ref",x["id"]) in links))[:12]
        matches = [x for x in rows if x.get("ref",x["id"]) in recent]
        if cmd=="find":
            return matches
        return {"project":matches,
                "shared":library(cmd,args.terms)}
    if cmd=="review":
        ids={r.get("ref",r["id"]) for r in rows if r["id"] in s["events"]}
        records=[r for r in rows if r["kind"]=="记录"]
        if ids:
            records=[r for r in records if r["id"] in ids]
        else:
            records=records[-5:]
        refs={r["id"] for r in records}
        return dict(s,draft=draft or {},records=records,updates=[r for r in rows if r.get("ref") in refs],outstanding=unresolved(rows))
    if cmd=="list":
        return [r for r in rows if not args.terms or r["time"].startswith(args.terms[0])]
    data = read_input()
    require(data,"key")
    key = data["key"].strip()
    if draft and draft.get("key")==key:
        raise ValueError("该标识已用于待完成的心得")
    if cmd=="add":
        require(data,"what","why","expect","check","actual")
        entry = clean(data,["what","why","expect","check","actual","open","risk","lesson","ai","growth","topic","event","state","evidence"])
        entry["kind"]="记录"
    elif cmd=="verify":
        require(data,"actual","evidence","state")
        if not any(r["kind"]=="记录" and r["id"]==data.get("ref") for r in rows):
            raise ValueError("ref 必须指向原始记录编号")
        entry = dict(clean(data,["actual","evidence","state","lesson","open","ai","event"]),ref=data["ref"],kind="验证")
        if entry["state"]=="不符":
            entry.setdefault("event","验证推翻预期")
    if "insights" in data:
        prior=next((i for i,r in enumerate(rows) if r["key"]==key),len(rows))
        entry["insights"]=read_insights(data,rows[:prior],entry)
    entry.update(clean(data,["issue","rework","ai_change","study","growth"]))
    if entry.get("state","待验证") not in ("待验证","符合","部分符合","不符"):
        raise ValueError("验证状态无效")
    if entry.get("state","待验证")!="待验证":
        require(entry,"evidence")
    for r in rows:
        if r["key"]==key:
            if any(entry.get(k)!=r.get(k) for k in (set(entry)|set(r))-{"key","time","id","turn","through","project"}):
                raise ValueError("同一 key 内容冲突，原记录未修改")
            return dict(s,id=r["id"],duplicate=True)
    rows.append(dict(entry,key=key,id=len(rows)+1,time=now()))
    return dict(status(rows,draft),id=len(rows))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root",type=Path)
    p.add_argument("--platform",choices=["codex","claude","cursor","workbuddy"])
    p.add_argument("--week",metavar="YYYY-MM-DD")
    p.add_argument("--all-projects",action="store_true")
    p.add_argument("--preview",action="store_true")
    p.add_argument("command",choices="impact feedback dashboard language hook insights familiar all find status open search review list add verify ask followup finish skip learn enable disable pause resume report".split())
    p.add_argument("terms",nargs="*")
    p.add_argument("--lang",choices=["zh","en"])
    p.add_argument("--days",type=int,default=28)
    p.add_argument("--until",help="Last local date, YYYY-MM-DD")
    p.add_argument("--save",action="store_true",help="Save a dashboard snapshot")
    p.add_argument("--history",action="store_true",help="Include feedback history in impact")
    args = p.parse_args()
    if args.history and args.command!="impact":
        p.error("--history is only supported by impact")
    if args.command=="feedback" and (args.terms or args.all_projects or args.preview or args.week or args.until):
        p.error("feedback 仅接受本项目的标准输入")
    if args.save and args.command!="dashboard":
        p.error("--save is only supported by dashboard")
    if args.command=="hook":
        return hook()
    root = (args.root or Path.cwd()).resolve()
    folder=vault()
    paused=pause_file(root)
    tag=root.name+"@"+project_id(root)[:12]
    enabled=enabled_file(root)
    prefs=folder/"projects"/tag/"familiar.json"
    language_file=prefs.with_name("language.txt")
    preferred=language_file.read_text(encoding="utf-8").strip() if language_file.is_file() else "zh"
    if preferred not in ("en","zh"):
        preferred="zh"
    if args.command=="language":
        if args.terms:
            if not active(root) or args.terms not in (["zh"],["en"]):
                raise ValueError("仅在已启用的项目使用 language zh 或 language en")
            preferred=args.terms[0]
            save(language_file,preferred)
        return preferred
    lang=args.lang or preferred
    if args.command=="familiar":
        topics=json.loads(prefs.read_text(encoding="utf-8")) if prefs.exists() else []
        if args.terms:
            if not active(root):
                raise ValueError("仅在已开启且未暂停的项目调整讲解偏好")
            op,*terms=args.terms
            if op not in ("add","remove") or not terms or not all(t.strip() for t in terms):
                raise ValueError("用 familiar add 或 familiar remove 加知识主题")
            selected={t.strip() for t in terms}
            topics=sorted(set(topics)|selected if op=="add" else set(topics)-selected)
            save(prefs,json.dumps(topics,ensure_ascii=False))
        return topics
    if args.command in ("report","dashboard","impact"):
        if args.terms:
            p.error("请用 --week YYYY-MM-DD 指定周内日期")
        db=folder/"history.sqlite3"
        history=[]
        feedback=[]
        if db.exists():
            with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as con:
                con.execute("BEGIN")
                feedback=impact.read(con,None if args.all_projects else project_id(root))
                query="SELECT data FROM entries"
                params=()
                if not args.all_projects:
                    query+=" WHERE project=?"
                    params=(project_id(root),)
                history=[json.loads(r[0]) for r in con.execute(query+" ORDER BY id",params)]
        directory=folder if args.all_projects else folder/"projects"/tag
        if args.command in ("dashboard","impact"):
            if args.week or not 1<=args.days<=366:
                p.error("dashboard / impact --days 1..366 --until YYYY-MM-DD")
            end=dt.date.fromisoformat(args.until) if args.until else dt.date.today()
            if end.toordinal()<args.days:
                p.error("时间段超出日期范围")
            if args.command=="impact":
                start=(end-dt.timedelta(days=args.days-1)).isoformat()
                cutoff=end.isoformat()
                items=growth.feedback_items([r for r in history if r["time"][:10]<=cutoff])
                result=impact.analyze(items,feedback,start,cutoff)
                if args.history:
                    result["history"]=[r for r in feedback if start<=r["time"][:10]<=cutoff]
                return dict(result,start=start,end=cutoff)
            import dashboard
            view_data=dashboard.build(history,tag,end,args.days,args.all_projects,lang,feedback)
            target=None
            if args.save and not args.preview and active(root) and (view_data["counts"]["entries"] or view_data["counts"]["feedback"]):
                target=directory/"reports"/f"growth-{end}-{args.days}-{lang}.html"
                save(target,view_data["html"])
            return dict(view_data,saved=str(target) if target else None)
        monday,markdown,has_data=growth.build(history,tag,args.week,args.all_projects,lang,feedback)
        path=None
        if has_data and not args.preview and active(root):
            directory=folder if args.all_projects else folder/"projects"/tag
            path=directory/"reports"/(monday+(".en" if lang=="en" else "")+".md")
            save(path,markdown)
        return dict(saved=str(path) if path else None,markdown=markdown)
    if args.command in ("enable","disable","pause","resume"):
        if not root.is_dir():
            raise ValueError("工作空间目录不存在")
        message = ""
        if args.command=="enable":
            if args.platform:
                setup = Path(__file__).resolve().with_name("setup_project.py")
                result=subprocess.run([sys.executable,str(setup),args.platform,str(root),"--rule-only"],
                                      capture_output=True,text=True)
                if result.returncode:
                    raise ValueError(result.stderr)
                message=result.stdout.strip()
            save(enabled,"enabled\n")
            paused.unlink(missing_ok=True)
        elif args.command=="disable":
            enabled.unlink(missing_ok=True)
            paused.unlink(missing_ok=True)
        elif not enabled.is_file():
            raise ValueError("工作空间未开启，请先明确开启开发日志")
        elif args.command=="pause":
            save(paused,"暂停记录\n")
        else:
            paused.unlink(missing_ok=True)
        return dict(root=str(root),enabled=enabled.is_file(),paused=paused.exists(),active=active(root),setup=message)
    interviewing = args.command in ("ask","followup","finish","skip")
    write = interviewing or args.command in ("add","verify","learn","feedback")
    if write and not enabled.is_file():
        raise ValueError("工作空间未开启开发日志")
    if paused.exists() and write:
        raise ValueError("本项目已暂停记录")
    if args.command=="learn":
        return library("learn",[])
    db = folder/"history.sqlite3"
    if not write and not db.exists():
        result=action(args,[])
    else:
        if write:
            folder.mkdir(parents=True,exist_ok=True)
            for sub in ["projects","knowledge","reports"]:
                (folder/sub).mkdir(exist_ok=True)
        with sqlite3.connect(str(db) if write else db.as_uri()+"?mode=ro",uri=not write,timeout=15) as con:
            if write:
                con.execute("BEGIN IMMEDIATE")
                con.execute("CREATE TABLE IF NOT EXISTS entries (id INTEGER PRIMARY KEY, project TEXT NOT NULL, data TEXT NOT NULL)")
            all_rows=[json.loads(r[0]) for r in con.execute("SELECT data FROM entries ORDER BY id")]
            rows=[r for r in all_rows if r["project"]==tag]
            before=len(rows)
            pid=project_id(root)
            draft=read_draft(con,pid)
            if args.command=="feedback":
                return impact.record(con,pid,growth.feedback_items(rows),read_input(),now())
            if interviewing:
                result,draft=interview(con,pid,rows,args.command,draft)
            else:
                result=action(args,all_rows if args.command in ("all","find") else rows,draft)
            if len(rows)>before:
                item=rows[-1]
                item.update(project=tag,id=len(all_rows)+1)
                result["id"]=item["id"]
                result.update(status(rows,draft))
                con.execute("INSERT INTO entries VALUES (?,?,?)",(item["id"],project_id(root),json.dumps(item,ensure_ascii=False)))
                all_rows.append(item)
                view(all_rows,folder)
    if isinstance(result,dict):
        if args.command=="status":
            result["language"]=lang
        result.update(root=str(root),vault=str(folder),project_tag=tag,enabled=enabled.is_file(),active=active(root),paused=paused.exists())
    return result

if __name__=="__main__":
    try:
        print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (ValueError,OSError,sqlite3.Error) as exc:
        sys.exit(str(exc))
