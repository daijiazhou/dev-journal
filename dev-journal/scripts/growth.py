"""Weekly development reports built from dated evidence, without conversation metrics."""
import datetime as dt
from collections import defaultdict
from urllib.parse import quote

TITLES = ("开发成果与验证", "技术学习与心得", "反复出现的问题", "被验证推翻的判断",
          "与 AI 协作的变化", "导致返工的习惯", "可跨项目复用的经验", "下一步学习建议")
EMPTY = ("本周没有开发或验证记录。","尚无明确的学习记录。","没有找到至少两次独立出现的同一问题。",
         "没有发现与预期不符的验证。","缺少可对照的协作变化证据。","没有明确记录返工原因。",
         "尚无可提炼的经验。","缺少可据以提出学习建议的记录。")

def period(day):
    date = dt.date.fromisoformat(day) if day else dt.date.today()
    monday = date - dt.timedelta(days=date.weekday())
    return monday.isoformat(), (monday+dt.timedelta(days=6)).isoformat()

def flat(text):
    return " ".join(text.split())

def source(row, combined):
    day = row["time"][:10]
    tag = row["project"]
    prefix = "../projects/"+quote(tag,safe="@")+"/" if combined else "../"
    label = (flat(tag)+" · " if combined else "")+day+" #"+str(row["id"])
    return f"[{label}]({prefix}daily/{day}.md)"

def grouped(items):
    groups=defaultdict(dict)
    for row, text in items:
        groups[flat(text).casefold()][row.get("ref",row["id"])]=row
    return groups.values()

def current(rows):
    """Keep the last full set per work item. Negative evidence invalidates earlier advice."""
    active={}
    for row in rows:
        ref=row.get("ref",row["id"])
        if row.get("state")=="不符":
            active.pop(ref,None)
        if row.get("insights"):
            active[ref]=[dict(i,ref=ref,source=row["id"],time=row["time"],project=row["project"])
                         for i in row["insights"]]
    # A reused suggestion depends on the exact revision, even after a later correction.
    valid=set()
    items=[]
    for i in sorted((i for group in active.values() for i in group),key=lambda i:i["source"]):
        if "reuse" in i and (i["reuse_source"],i["topic"]) not in valid:
            continue
        valid.add((i["source"],i["topic"]))
        items.append(i)
    return sorted(items,key=lambda i:-i["source"])

def describe(item):
    text=(f"{item['topic']} · {item['basis']}。可以学到：{item['learn']}。"
          f"注意：{item['caution']}。下次：{item['next']}")
    if "reuse" in item:
        text+=f"。复用 #{item['reuse']} · {item['application']}"
    return text

def build(rows, tag, day=None, combined=False):
    start,end=period(day)
    history=[r for r in rows if (combined or r["project"]==tag) and r["time"][:10]<=end]
    week=[r for r in history if start<=r["time"][:10]]
    scope="全部项目" if combined else flat(tag)
    header=[f"# 个人开发成长报告 · {start} 至 {end}", "", f"范围　{scope}",""]
    if not week:
        return start,"\n".join(header+["本周没有日志，无法判断开发进展或个人成长。",""]),False
    originals={r["id"]:r for r in history if r["kind"]=="记录"}
    latest={r["ref"]:r for r in history if r["kind"]=="验证"}
    parts=[[] for _ in TITLES]
    def emit(i, text, *refs):
        links=" · ".join(dict.fromkeys(source(r,combined) for r in refs))
        parts[i].append("- "+flat(text)+"　"+links)
    suggestions=[]
    seen=set()
    ai_history={}
    for old in history:
        if old["time"][:10]<start and old.get("ai") and old.get("topic"):
            ai_history[(old["project"],old["topic"])]=old
    active=current(history)
    for item in active:
        if item["time"][:10]<start:
            continue
        orig=originals[item["ref"]]
        source_row=next(r for r in week if r["id"]==item["source"])
        emit(1,"值得学 · AI 提炼 · "+describe(item),orig,source_row)
        if "reuse" in item:
            emit(6,"实际复用 · "+item["topic"]+" · "+item["application"],originals[item["reuse"]],source_row)
        suggestions.append((0,item["next"],source_row))
    for row in week:
        if row["kind"]=="复盘":
            emit(1,"问答心得 · "+row["summary"],row)
            continue
        rid=row.get("ref",row["id"])
        orig=originals.get(rid,row)
        result=latest.get(rid,orig)
        if rid not in seen:
            seen.add(rid)
            state=result.get("state","待验证")
            label="本周工作" if orig["time"][:10]>=start else "早期工作，本周复验"
            detail=result["actual"]
            if result.get("evidence"):
                detail+="。证据："+result["evidence"]
            emit(0,f"{label} · {orig.get('what','历史任务')}（{state}）— {detail}",orig,result)
            if result.get("open") or state!="符合":
                emit(0,"待核对 · "+(result.get("open") or orig.get("check","复核结果")),orig,result)
        if row.get("growth"):
            emit(1,"学习观察 · "+row["growth"],row)
        if row.get("state")=="不符":
            detail="原预期「"+orig.get("expect","未记录")+"」，实测「"+row["actual"]+"」。依据："+row["evidence"]
            if result["id"]!=row["id"]:
                detail+="。后续复验（"+result["state"]+"）"+result["actual"]
            emit(3,detail,orig,row,result)
        if row.get("ai_change"):
            emit(4,"协作前后对照 · "+row["ai_change"],row)
        elif row.get("ai"):
            prior=ai_history.get((row["project"],row.get("topic")))
            if prior:
                emit(4,"同主题对照 · 此前："+prior["ai"]+"。本周："+row["ai"],prior,row)
            else:
                emit(4,"协作观察（尚不能据此判断进步）· "+row["ai"],row)
        if row.get("lesson"):
            emit(6,"候选做法 · "+row["lesson"],row)
        if row.get("study"):
            suggestions.append((1,row["study"],row))
    for idx,field in [(2,"issue"),(5,"rework")]:
        for group in grouped((r,r[field]) for r in week if r.get(field)):
            items=list(group.values())
            if len(items)<2 and idx==2:
                continue
            label=items[0][field]
            count=f"{len(items)} 项独立工作" if len(items)>1 else "单次观察，尚不能判定为习惯"
            emit(idx,label+"（"+count+"）",*items)
            if len(items)>1:
                suggestions.append((1,"针对「"+label+"」复现一次，整理预防步骤并用新样例检验",*items))
    for _,text,*refs in sorted(suggestions,key=lambda item:item[0])[:3]:
        emit(7,text,*refs)
    if not parts[7] and any(r.get("lesson") for r in week):
        row=next(r for r in reversed(week) if r.get("lesson"))
        emit(7,"用另一个场景检验这条经验的边界，并记录一个反例："+row["lesson"],row)
    lines=header+["每条结论附来源日期与日志编号。跨项目经验需确认适用条件后再推广。",""]
    for i,title in enumerate(TITLES):
        lines.extend([f"## {i+1}. {title}","",*(parts[i] or [EMPTY[i]]),""])
    return start,"\n".join(lines),True
