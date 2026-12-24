"""Explicit user feedback. A source is an exact insight revision, not a task."""
import json

OPTIONS = {"novelty": ("new", "known", "unclear"),
           "risk": ("caught", "none", "unclear"),
           "reuse": ("applied", "not_yet", "unclear")}
LABELS = {
    "new": ("有新意", "New to me"), "known": ("已知", "Already known"),
    "caught": ("提醒后提前发现风险", "Risk spotted after the warning"),
    "none": ("未帮我发现风险", "No risk spotted from this warning"),
    "applied": ("本人确认复用", "Reuse confirmed by me"),
    "not_yet": ("尚未复用", "Not yet applied"),
    "novelty": ("新意", "Novelty"), "risk": ("风险", "Risk"), "reuse": ("复用", "Reuse"),
    "unclear": ("暂不确定", "Unsure"),
}


def read(con, project=None):
    if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='feedback'").fetchone():
        return []
    query = "SELECT data FROM feedback"
    if project is not None:
        query += " WHERE project=?"
    return [json.loads(r[0]) for r in con.execute(query+" ORDER BY id", () if project is None else (project,))]


def record(con, project, active, data, timestamp):
    allowed = {"key", "source", "topic", "dimension", "value", "target", "note"}
    if set(data)-allowed:
        raise ValueError("只接受结构化反馈，不要附加对话或其他字段")
    for name in ("key", "topic", "dimension", "value", "note"):
        if name=="note" and name not in data:
            continue
        if not isinstance(data.get(name),str) or not data[name].strip():
            raise ValueError("缺少反馈字段 "+name)
        data[name] = data[name].strip()
    dimension, value = data["dimension"], data["value"]
    if dimension not in OPTIONS or value not in (*OPTIONS[dimension], "withdraw"):
        raise ValueError("反馈选项无效")
    if type(data.get("source")) is not int or data["source"] < 1:
        raise ValueError("source 应为收获来源编号")
    if len(data.get("note",""))>240 or (value=="caught" and not data.get("note")):
        raise ValueError("请用不超过 240 字的脱敏说明记录实际发现的风险")
    if (value=="applied") != ("target" in data) or ("target" in data and type(data["target"]) is not int):
        raise ValueError("仅确认复用时必须提供目标收获的 source 作为 target")
    events = read(con, project)
    for event in events:
        if event["key"] == data["key"]:
            if data != {k:v for k,v in event.items() if k!="time"}:
                raise ValueError("反馈 key 已使用，修改时请用新 key")
            return {"duplicate":True}
    item = next((i for i in active if (i["source"],i["topic"])==(data["source"],data["topic"])),None)
    if not item:
        raise ValueError("请重新查询当前项目 insights，核对有效 source 和原文 topic")
    if value=="applied" and not any(i["source"]==data["target"] and i.get("reuse_source")==item["source"]
                                    and i["topic_key"]==item["topic_key"] for i in active):
        raise ValueError("目标需要有仍有效的同主题复用记录和应用证据")
    con.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, project TEXT NOT NULL,"
                " token TEXT NOT NULL, data TEXT NOT NULL, UNIQUE(project,token))")
    con.execute("INSERT INTO feedback(project,token,data) VALUES(?,?,?)",
                (project,data["key"],json.dumps(dict(data,time=timestamp),ensure_ascii=False)))
    return {"duplicate":False}


def analyze(active, events, start, end):
    """Count distinct current insights, once per dimension. A correction supersedes its prior answer."""
    latest = {}
    for event in events:
        if event["time"][:10] <= end:
            latest.setdefault((event["source"],event["topic"]),{})[event["dimension"]] = event
    targets = {(i.get("reuse_source"),i["topic_key"],i["source"]):i for i in active if "reuse" in i}
    summary = dict(new=0,known=0,caught=0,none=0,applied=0,not_yet=0,unanswered=0)
    items = []
    for item in active:
        source,topic = item["source"],item["topic"]
        answers = {}
        for dim,event in latest.get((source,topic),{}).items():
            if event["value"]=="withdraw":
                continue
            answer = {k:v for k,v in event.items() if k not in ("key","source","topic","dimension")}
            if event["value"]=="applied":
                target = targets.get((source,item["topic_key"],event["target"]))
                if not target:
                    continue
                answer["application"] = target["application"]
            answers[dim] = answer
        if item["time"][:10] < start:
            answers = {dim:a for dim,a in answers.items() if a["time"][:10]>=start}
            if not answers:
                continue
        if not answers:
            summary["unanswered"] += 1
        for dim,answer in answers.items():
            value = answer["value"]
            if value=="unclear":
                value = dim+"_unclear"
            summary[value] = summary.get(value,0)+1
        items.append(dict(source=source,ref=item["ref"],topic=topic,project=item["project"],
                          learn=item["learn"],basis=item["basis"],caution=item["caution"],answers=answers))
    for dim in OPTIONS:
        summary.setdefault(dim+"_unclear",0)
        summary[dim+"_unanswered"] = sum(dim not in i["answers"] for i in items)
    return dict(items=items,summary=summary)


def describe(dim,answer,lang):
    idx = int(lang=="en")
    value = answer["value"]
    label = LABELS[value][idx]
    if value=="unclear":
        label = LABELS[dim][idx]+" · "+label
    if "target" in answer:
        label += " → #"+str(answer["target"])+" · "+answer["application"]
    if answer.get("note"):
        label += " · "+answer["note"]
    return label
