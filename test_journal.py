import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

script = Path(__file__).resolve().parent / "dev-journal/scripts/journal.py"
def run(cmd, data=None, *terms, project="甲", fail=False):
    p = subprocess.run([sys.executable,str(script),"--root",str(base/project),cmd,*terms],
        input=json.dumps(data),text=True,capture_output=True)
    if fail:
        assert p.returncode, p.stdout
        return
    assert p.returncode==0, p.stderr
    return json.loads(p.stdout)

def record(n,**kw):
    return dict(dict(key=str(n),what="评估查询缓存",why="重复访问",expect="节省耗时",
                     actual="尚无测量",check="回放请求"),**kw)

with tempfile.TemporaryDirectory() as d:
    base=Path(d)
    os.environ["DEV_JOURNAL_HOME"]=str(base/"经验")
    for p in ["甲","乙"]:
        (base/p).mkdir()
    assert "count" not in run("status") and not (base/"甲/.dev-journal").exists()
    event=dict(hook_event_name="UserPromptSubmit",turn_id="x",cwd=str(base/"甲"),prompt="PRIVATE")
    assert not run("status")["enabled"] and run("hook",event)=={}
    for command in ["add","verify","finish","learn","resume"]:
        run(command,record(1),fail=True)
    assert not (base/"经验").exists()
    assert run("enable")["active"]
    hook=run("hook",event)
    assert hook and run("hook",dict(event,session_id="another"))["hookSpecificOutput"]
    assert run("hook",dict(event,cwd=str(base/"乙")))=={}
    nested=base/"甲"/"nested"
    nested.mkdir()
    assert run("hook",dict(event,cwd=str(nested)))=={}
    nested.rmdir()
    assert run("hook",event)==hook and "PRIVATE" not in str(hook)
    assert run("add",record(1))["id"]==1
    assert run("add",record(1))["duplicate"]
    run("add",record(1,what="冲突"),fail=True)
    assert run("add",record(1,key="1b"))["id"]==2
    run("add",record(2,state="符合"),fail=True)
    with ThreadPoolExecutor(5) as pool:
        results=list(pool.map(lambda n:run("add",record(n)),[2,3,4,5,6,7,8,8,9,10,11]))
    assert len(run("list"))==12 and not any(r["due"] for r in results)
    assert all("turn" not in r for r in run("list"))
    assert not {"count","batch","total","threshold"} & run("status").keys()
    initial=run("review")
    assert run("add",record(13,event="模块完成"))["due"]
    q=dict(key="qa",question="关键证据是什么？")
    run("ask",dict(q,latest=initial["latest"]),fail=True)
    assert not run("ask",dict(q,latest=run("review")["latest"]))["due"]
    assert run("review")["draft"]["question"]==q["question"]
    assert not run("status",project="乙")["pending"]
    run("finish",dict(q,summary="没有回答"),fail=True)
    assert not any(r["kind"]=="复盘" for r in run("list"))
    nxt="如何验证？"
    run("followup",dict(q,answer="看接口响应",next=nxt))
    run("finish",dict(q,answer="过期",summary="错误"),fail=True)
    assert run("review")["draft"]["dialogue"][0]["answer"]=="看接口响应"
    run("add",record(14,event="问题复现"))
    third="下次先查哪里？"
    assert run("review")["can_followup"]
    assert not run("followup",dict(q,question=nxt,answer="对照页面",next=third))["can_followup"]
    run("pause")
    run("resume")
    assert not run("review")["can_followup"]
    run("followup",dict(q,question=third,answer="缓存",next="第四问？"),fail=True)
    assert run("review")["pending"]==third
    completed=dict(q,question=third,answer="缓存",summary="先定位差异")
    assert run("finish",completed)["due"]
    assert len(run("list")[-1]["dialogue"])==3
    run("finish",completed,fail=True)
    skip=dict(key="skip",question="还有补充？")
    run("ask",dict(skip,latest=run("review")["latest"]))
    assert not run("skip",skip)["due"]
    assert not run("status")["pending"]
    manual=dict(key="manual",question="印象最深的事？")
    run("ask",dict(manual,latest=run("review")["latest"]))
    run("finish",dict(manual,answer="排查",summary="记录复现条件"))
    assert len(run("list")[-1]["dialogue"])==1
    run("verify",dict(key="test",ref=1,actual="降低 10%",state="符合",evidence="回放记录"))
    assert all(x["id"]!=1 for x in run("open"))
    assert "降低 10%" in str(run("search",None,"查询缓存"))
    assert not run("list",project="乙")
    assert not run("search",None,"缓存",project="乙")["project"]
    run("learn",dict(principle="缓存前测量",scope="读密集",exception="写多",source="练习 #1"))
    assert run("search",None,"缓存",project="乙")["shared"]
    run("pause")
    assert run("hook",event)=={}
    run("add",record(12),fail=True)
    run("resume")
    assert not run("add",record(12))["due"]
    projects=base/"经验/projects"
    first=projects/run("status")["project_tag"]
    reviews=list((first/"reviews").glob("*.md"))
    assert len(reviews)==2
    assert any(all(t in f.read_text() for t in [q["question"],"看接口响应",nxt,"对照页面","先定位差异"]) for f in reviews)
    assert "/10" not in (first/"index.md").read_text()
    run("verify",dict(key="regression",ref=1,actual="回归失败",state="不符",evidence="第二次回放",open="查原因"))
    snapshot=run("review")
    assert snapshot["due"] and 1 in [r["id"] for r in snapshot["records"]]
    assert snapshot["updates"][-1]["actual"]=="回归失败"
    stop=dict(hook_event_name="stop",status="completed",loop_count=0,workspace_roots=[str(base/"甲")])
    assert run("hook",stop)["followup_message"]
    assert not run("hook",dict(stop,loop_count=1))
    for platform in ("codex","claude","cursor","workbuddy"):
        path=base/platform
        path.mkdir()
        existing=path/"AGENTS.md"
        existing.write_text("preserve")
        for _ in range(2):
            subprocess.run([sys.executable,str(script.with_name("setup_project.py")),platform,str(path)],check=True,capture_output=True)
        assert existing.read_text()=="preserve"
        for config in path.rglob("*.json"):
            hooks=json.loads(config.read_text())["hooks"]
            if "UserPromptSubmit" in hooks:
                import shlex
                cmd=hooks["UserPromptSubmit"][0]["hooks"][0]["command"]
                got=subprocess.check_output(shlex.split(cmd),input=json.dumps(event),text=True)
                assert json.loads(got)==hook
    assert run("enable",project="乙")["active"]
    assert run("add",record(1,what="乙项目测试"),project="乙")["id"]>0
    assert not run("search",None,"乙项目测试")["project"]
    assert run("find",None,"乙项目测试")[0]["project"].startswith("乙@")
    assert len(run("all"))==len(run("list"))+1
    assert not list((base/"甲").iterdir()) and not list((base/"乙").iterdir())
    assert len(list(base.rglob("*.sqlite3")))==1
    second=projects/run("status",project="乙")["project_tag"]
    for directory, own, other in [(first,"甲@","乙@"),(second,"乙@","甲@")]:
        for file in directory.rglob("*.md"):
            assert own in file.read_text() and other not in file.read_text()
        assert (directory/"index.md").exists()
    assert {p.name for p in (first/"daily").glob("*.md")} & {p.name for p in (second/"daily").glob("*.md")}
    assert not (base/"经验/daily").exists()
    main_index=(base/"经验/index.md").read_text()
    assert "甲@" in main_index and "乙@" in main_index and "乙项目测试" not in main_index
    assert "乙项目测试" in (second/"index.md").read_text()
    assert "查原因" in (first/"index.md").read_text()
    assert not run("disable")["enabled"]
    assert not run("hook",event) and not run("hook",stop)
    assert run("status",project="乙")["active"]
    run("resume",fail=True)
    assert run("enable")["active"] and run("status")["due"]
    assert not run("status",project="codex")["active"]
    for _ in range(2):
        assert run("enable",None,"--platform","codex",project="codex")["active"]
    rule=(base/"codex/AGENTS.md").read_text()
    assert rule.startswith("preserve") and rule.count("<!-- dev-journal:start -->")==1
    print("PASS: opt-in, new session, isolation, disable, re-enable, rules, Q&A, skip, manual, no counters, deduplication, evidence, event recovery, races, library, hooks, pause, exports")
