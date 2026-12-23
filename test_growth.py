"""Run in a clean vault. --example writes a synthetic Markdown sample."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

script=Path(__file__).resolve().parent/"dev-journal/scripts/journal.py"

def call(*cmd, project="示例商城", data=None):
    p=subprocess.run([sys.executable,"-B",str(script),"--root",str(base/project),*cmd],
                     input=json.dumps(data),text=True,capture_output=True,check=True)
    return json.loads(p.stdout)

def add(key,what,**kwargs):
    data=dict(what=what,key=key,topic="缓存排查",why="页面价格滞后",expect="刷新后立即显示新价格",
              actual="初步排查",check="修改价格并比对接口、页面和缓存")
    return call("add",data=dict(data,**kwargs))["id"]

def verify(key,ref,state,actual,**kwargs):
    call("verify",data=dict(key=key,ref=ref,state=state,actual=actual,evidence="用例 "+key,**kwargs))

with tempfile.TemporaryDirectory() as d:
    base=Path(d)
    vault=base/"vault"
    os.environ["DEV_JOURNAL_HOME"]=str(vault)
    for name in ("示例商城","另一个项目"):
        (base/name).mkdir()
    week=("report","--week","2027-01-01")
    assert not call(*week)["saved"] and not vault.exists()
    call("enable")
    prior=add("prior","调整商品缓存时长",ai="让 AI 直接改代码，未先约定复现步骤")
    verify("P01",prior,"不符","接口是新价，列表仍是旧价",issue="旧价未刷新")
    verify("P02",prior,"符合","补齐列表失效逻辑，刷新后显示新价",growth="验证了缓存过期和主动失效的区别")
    first=add("product","修复详情页价格刷新",state="符合",actual="商品改价后详情页立即更新",evidence="回归用例 D1",
        ai="先给 AI 复现步骤和期望结果，再让它写回归用例",issue="详情缓存遗漏",rework="评审时漏列受影响页面",
        insights=[dict(topic="缓存失效",basis="改价后详情页立即更新，购物车仍待检查",
                       learn="写入成功不保证每个读取入口都使用了新价格",
                       caution="只测详情页无法证明购物车价格正确",
                       next="改价后分别打开详情页和购物车，对照接口返回值")],
        lesson="多页面共享数据时，改动前列出所有读取入口和各自的缓存失效条件。")
    verify("D2",first,"符合","第二次回归通过",issue="详情缓存遗漏")
    add("order","排查购物车旧价格",issue="旧价未刷新",rework="评审时漏列受影响页面",
        open="补充多标签页改价回归用例",study="用两个标签页模拟并发改价，比较主动失效与定时过期的可见延迟。")
    add("next","不应进入本周")
    call("enable",project="另一个项目")
    call("add",project="另一个项目",data=dict(key="a",what="独立项目样本",why="测试",expect="通过",actual="通过",check="对照"))
    with sqlite3.connect(vault/"history.sqlite3") as con:
        for (i,raw),date in zip(con.execute("SELECT id,data FROM entries ORDER BY id").fetchall(),
            ["2026-12-27","2026-12-28","2026-12-29","2026-12-30","2026-12-31","2027-01-03","2027-01-04","2026-12-31"]):
            item=json.loads(raw)
            item["time"]=date+"T12:00:00+08:00"
            con.execute("UPDATE entries SET data=? WHERE id=?",(json.dumps(item),i))
    before=call("status")
    assert not call(*week,"--preview")["saved"]
    result=call(*week)
    path=Path(result["saved"])
    text=path.read_text()
    assert path.name=="2026-12-28.md" and text==result["markdown"]
    assert "不应进入本周" not in text and "独立项目样本" not in text
    assert "早期工作" in text and "后续复验（符合）" in text and "此前" in text
    assert "旧价未刷新（2 项独立工作）" in text and "详情缓存遗漏" not in text
    assert "评审时漏列受影响页面（2 项独立工作）" in text
    assert text.count("## ")==8 and "主动失效" in text and "多页面共享" in text
    assert call(*week)==result and call("status")==before
    multi=call(*week,"--all-projects")
    assert "独立项目样本" in multi["markdown"] and Path(multi["saved"]).parent==vault/"reports"
    call("pause")
    assert not call(*week)["saved"]
    if "--example" in sys.argv:
        import re
        sample=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',text)
        sample=re.sub("示例商城@[a-f0-9]+","示例商城",sample)
        Path(sys.argv[sys.argv.index("--example")+1]).write_text("> 虚构示例，仅用于演示。编号对应示例数据。\n\n"+sample)
    print("PASS: weekly boundaries, historical verification, repeat detection, project separation, preview, pause, idempotence")
