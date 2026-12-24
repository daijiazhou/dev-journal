"""Self-contained offline snapshots. All journal content is escaped text."""
from collections import Counter
from datetime import timedelta
from html import escape
import base64
import hashlib
import growth
import impact

MARK = """<svg viewBox="0 0 48 48" width="36" height="36" aria-hidden="true">
<path fill="#789aff" d="M3 6q11-2 20 5v33Q14 38 3 39z"/>
<path fill="#baceff" d="M26 11q8-6 19-5v13l-5 4V12q-5 0-9 3v18l-5 6z"/>
<path fill="none" stroke="#45dfb1" stroke-width="5" d="m27 34 6 6 13-15"/>
<path stroke="#101725" fill="none" stroke-width="3" d="m15 17-6 5 6 6"/></svg>"""

CSS = """
:root{color-scheme:dark;--bg:#0d1119;--panel:#141b27;--line:#2a3446;--text:#eef3fc;--muted:#aab7cb;--blue:#95b4ff;--green:#55dbae;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.58 system-ui,sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
header,main{max-width:1220px;margin:auto;padding:0 32px}header,nav,.brand,.row,.metric{display:flex;align-items:center;gap:12px}
header{height:68px;justify-content:space-between;border-bottom:1px solid var(--line)}.brand{font:700 18px var(--mono);letter-spacing:-.05em}
small,time,footer,.muted{color:var(--muted);font:13px/1.55 var(--mono)}main{padding-block:30px}
h1,h2,h3{font-family:var(--mono);line-height:1.3;letter-spacing:-.025em;margin:0}h1{font-size:clamp(24px,3vw,34px)}h2{font-size:18px}h3{font-size:15px}
.layout{display:grid;grid-template-columns:244px minmax(0,1fr);gap:30px;margin-top:24px}
aside{align-self:start;padding:20px;background:var(--panel);border-radius:10px}
.metric{justify-content:space-between;padding:7px 0;color:var(--muted)}
b{color:var(--text);font:600 17px var(--mono)}strong{color:var(--green);font-weight:600}
.bar{height:5px;background:var(--line);margin-bottom:12px;border-radius:2px}
.bar i{display:block;background:var(--blue);height:100%;border-radius:inherit}
hr{border:0;border-top:1px solid var(--line);margin:18px 0}
nav{flex-wrap:wrap;margin-bottom:14px}input,select,button{font:inherit;background:var(--panel);border:1px solid #384961;color:var(--text);border-radius:6px;padding:8px 12px;min-width:0;max-width:100%}
input[type=date]{width:156px}input[type=search]{flex:1;min-width:130px}select,button,summary{cursor:pointer}
button:hover,select:hover,summary:hover{background:#202b3d}input::placeholder{color:var(--muted)}
:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.row{justify-content:space-between;flex-wrap:wrap}
details{border-bottom:1px solid var(--line)}details[open]{background:var(--panel);border-radius:9px;margin:10px 0;border-color:transparent}
summary{list-style:none;display:grid;grid-template-columns:72px 1fr 16px;gap:12px;align-items:center;padding:14px;border-radius:8px}
summary::-webkit-details-marker{display:none}summary:after{content:"+";color:var(--muted);font:20px var(--mono)}
details[open] summary:after{content:"−"}summary span{font-weight:600}summary small{display:block;color:var(--blue)}
.body{margin:0 20px 0 30px;padding:0 0 15px 18px;border-left:2px solid var(--line);position:relative}
.body:before{content:"";position:absolute;left:-5px;top:9px;background:var(--green);width:8px;height:8px;border-radius:50%}
p{margin:4px 0 13px}dt{color:var(--muted);font:13px var(--mono)}dd{margin:4px 0 12px}
dl{margin:0}blockquote{margin:0 0 16px;background:#0c1422;padding:12px 15px;border-radius:6px}
footer{padding-top:20px}aside small{display:block}article[hidden]{display:none}
@media(max-width:760px){header,main{padding-inline:16px}.layout{grid-template-columns:1fr;gap:18px}aside{padding:14px}.metrics{display:grid;grid-template-columns:1fr 1fr;gap:0 18px}.metric{gap:7px}.topics{display:none}summary{grid-template-columns:1fr 15px;gap:3px}summary time{grid-column:1/-1}.body{margin-left:16px;padding-left:12px}nav{display:grid;grid-template-columns:1fr auto;gap:6px}input[type=search]{grid-column:1/-1}input[type=date]{width:100%;grid-column:1/-1;grid-row:3}select,button,input{min-height:44px}header small{max-width:40%;text-align:right}}
@media print{nav,button{display:none}.layout{display:block}details{break-inside:avoid}}
"""
JS = """
const q=id=>document.getElementById(id), items=[...document.querySelectorAll('article')];
function filter(){
 let n=0;
 for(const item of items){
   item.hidden=(q('type').value && item.dataset.type!==q('type').value) ||
     item.dataset.date<q('since').value ||
     !item.textContent.toLowerCase().includes(q('query').value.trim().toLowerCase());
   if(!item.hidden)n++;
 }
 q('total').textContent=n;
 q('none').hidden=n>0;
}
for(const id of ['type','since','query'])q(id).addEventListener('input',filter);
q('clear').onclick=()=>{q('query').value='';q('type').value='';q('since').value=q('since').min;filter()};
filter();
"""


def build(rows, tag, end, days=28, combined=False, lang="zh", feedback=()):
    def tr(c, e):
        return e if lang == "en" else c

    start = (end-timedelta(days=days-1)).isoformat()
    end = end.isoformat()
    history = [r for r in rows if r["time"][:10] <= end and (combined or r["project"] == tag)]
    selected = [r for r in history if r["time"][:10] >= start]
    sources = {r["id"]: r for r in history}
    events = {r.get("ref",r["id"]): r for r in history}
    insights = [i for i in growth.current(history) if i["time"][:10] >= start]
    tasks = {r.get("ref",r["id"]) for r in selected if r["kind"]!="复盘"}
    reviews = [r for r in selected if r["kind"]=="复盘"]
    counts = dict(entries=len(selected), work=len(tasks), insights=len(insights),
                  reuse=len({i["ref"] for i in insights if "reuse" in i}), reflection=len(reviews))
    title = tr("个人开发收获","Learning journal")
    scope = tr("全部项目","All projects") if combined else tag
    kinds = dict(learn=tr("AI 提炼","AI takeaway"),reuse=tr("实际复用","Applied"),
                 review=tr("本人心得","Reflection"),change=tr("结论修正","Revision"),
                 work=tr("开发与验证","Work and checks"))
    def field(name, value):
        return f'<dt>{name}</dt><dd>{escape(str(value))}</dd>' if value else ''
    def evidence(r):
        return " · ".join(filter(None,[r["time"][:10],r["project"] if combined else "",
                           '#'+str(r["id"]),r.get("actual",""),r.get("evidence","")]))
    entries=[]
    def add(kind, r, heading, body, opened=False):
        date=r["time"][:10]
        detail=" open" if opened else ""
        entries.append(f'<article data-type="{kind}" data-date="{date}"><details{detail}><summary>'
                       f'<time datetime="{date}">{date[5:]}<br>#{r["id"]}</time>'
                       f'<span><small>{kinds[kind]}</small>{escape(heading)}</span></summary>'
                       f'<div class="body"><dl>{body}</dl></div></details></article>')
    impact_view=impact.analyze(growth.feedback_items(history),feedback,start,end)
    rated=[i for i in impact_view["items"] if i["answers"]]
    counts["feedback"]=len(rated)
    panel=""
    if rated:
        stats=impact_view["summary"]
        kinds["feedback"]=tr("本人反馈","My feedback")
        panel="<hr><h3>"+kinds["feedback"]+"</h3>"
        for dimension,keys in impact.OPTIONS.items():
            if stats[dimension+"_unanswered"]==len(impact_view["items"]):
                continue
            for key in keys:
                count=stats[dimension+"_unclear" if key=="unclear" else key]
                if count:
                    label=impact.LABELS[key][int(lang=="en")]
                    if key=="unclear":
                        label=impact.LABELS[dimension][int(lang=="en")]+" · "+label
                    panel+=f'<div class="metric">{label}<b>{count}</b></div>'
        panel+="<small>"+tr("每条收获各项只取最新反馈。未评价不代表无帮助。","Latest response per lesson and question. Missing feedback is unknown.")+"</small>"
    topics=Counter()
    for index,i in enumerate(insights):
        topics[i["topic"]]+=1
        ref=i["ref"]
        orig=sources[ref]
        source=sources[i["source"]]
        body=field(tr("产物依据","Basis"),i["basis"])
        body+=field(tr("可以学到","Lesson"),i["learn"])
        body+=field(tr("边界与风险","Caution"),i["caution"])
        if "reuse" in i:
            body+=field(tr("如何复用","Application"),i["application"])
            previous=sources[i["reuse_source"]]
            earlier=next(x for x in previous["insights"] if growth.topic_key(x["topic"])==growth.topic_key(i["topic"]))
            body+=field(tr("原经验","Earlier source"),earlier["learn"]+" · "+evidence(previous))
        if index<3:
            body+=field('<strong>'+tr("下次试试","Try next")+'</strong>',i["next"])
        origin=evidence(source)
        if source.get("actual")==i["basis"]:
            origin=evidence(dict(source,actual=""))
        body+=field(tr("来源","Source"),origin)
        if events[ref]!=source:
            body+=field(tr("后续验证","Later check"),evidence(events[ref]))
        add("reuse" if "reuse" in i else "learn",source,
            i["topic"]+" · "+orig["what"],body,not entries)
    for item in rated:
        src=sources[item["source"]]
        body=field(tr("原收获","Original lesson"),item["learn"])
        body+=field(tr("产物依据","Basis"),item["basis"])
        for dim,answer in item["answers"].items():
            body+=field(impact.LABELS[dim][int(lang=="en")]+" · "+answer["time"][:10],impact.describe(dim,answer,lang))
        body+=field(tr("来源","Source"),evidence(src))
        last=max(a["time"] for a in item["answers"].values())
        add("feedback",dict(src,time=last),item["topic"]+" · "+sources[item["ref"]]["what"],body,not entries)
    for r in reversed(reviews):
        add("review",r,r["summary"],field(tr("记录","Record"),evidence(r)))
    for r in reversed(selected):
        if r.get("state")=="不符":
            orig=sources[r.get("ref",r["id"])]
            body=field(tr("原预期","Expected"),orig.get("expect"))
            body+=field(tr("反例","Counterexample"),evidence(r))
            last=events[orig["id"]]
            if last!=r:
                body+=field(tr("后续验证","Later check"),evidence(last))
            add("change",r,orig["what"],body)
    for ref in sorted(tasks,key=lambda k:events[k]["id"],reverse=True):
        orig,last=sources[ref],events[ref]
        body=field(tr("依据与取舍","Reason"),orig.get("why"))
        body+=field(tr("结果","Result"),evidence(last))
        body+=field(tr("待办","Pending"),last.get("open"))
        add("work",last,orig["what"]+" · "+growth.state_label(last.get("state","待验证"),lang),body)
    metrics="".join(f'<div class="metric">{label}<b>{counts[k]}</b></div>' for k,label in [
        ("work",tr("工作事项","Work items")),("insights",tr("有效收获","Takeaways")),
        ("reuse",tr("复用事项","Applications")),("reflection",tr("个人心得","Reflections"))])
    bars="".join(f'<div class="row">{escape(k)}<small>{n}</small></div>'
                 f'<div class="bar"><i style="width:{100*n/max(topics.values()):.2f}%"></i></div>'
                 for k,n in topics.most_common(6))
    options="".join(f'<option value="{k}">{v}</option>' for k,v in kinds.items())
    digest=base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    search=tr("搜索主题、证据或编号","Search topics, evidence or IDs")
    html=f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'">
<title>{title} · Dev Journal</title><style>{CSS}</style>
<header><div class="brand">{MARK}Dev Journal</div><small>{tr("离线快照","Offline snapshot")}</small></header>
<main><div class="row"><h1>{title}</h1><time>{start} — {end}</time></div>
<div class="muted">{escape(scope)}</div><div class="layout"><aside>
<h3>{tr("本期概览","Period summary")}</h3><div class="metrics">{metrics}</div>
{panel}<div class="topics"><hr><h3>{tr("收获主题","Topics")}</h3>{bars or tr("尚无有效收获","No active takeaways")}</div>
<hr><small>{tr("按完整时间段汇总。只统计有记录的应用，不能据此判断掌握程度。","Full period totals. Recorded applications do not establish mastery.")}</small></aside>
<section><nav aria-label="{tr("筛选","Filter")}"><input type="search" id="query" aria-label="{search}" placeholder="{search}">
<select id="type" aria-label="{tr("类别","Type")}"><option value="">{tr("全部类别","All types")}</option>{options}</select>
<input id="since" aria-label="{tr("起始日","Since")}" type="date" value="{start}" min="{start}" max="{end}">
<button id="clear">{tr("重置","Reset")}</button></nav>
<div class="row"><h2>{tr("收获与依据","Findings and evidence")}</h2><small aria-live="polite">{tr("显示","Showing")} <span id="total">{len(entries)}</span></small></div>
<p id="none" {'hidden' if entries else ''}>{tr("没有匹配记录。可重置筛选或扩大报告时间范围。","No matches. Reset filters or generate a wider date range.")}</p>
{''.join(entries)}</section></div>
<footer>{tr("仅供个人回顾。快照包含项目内容，分享前请脱敏。","Private project data. Redact before sharing.")}</footer></main>
<script>{JS}</script></html>"""
    return dict(html=html,counts=counts)
