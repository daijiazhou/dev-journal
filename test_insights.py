"""Exercise the documented example without touching the user's vault."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

skill=Path(__file__).resolve().parent/"dev-journal"
def call(*args,data=None,project="A",reject=False):
    proc=subprocess.run([sys.executable,"-B",str(skill/"scripts/journal.py"),"--root",str(base/project),*args],
                        env=dict(os.environ,DEV_JOURNAL_HOME=str(base/"vault")),
                        input=json.dumps(data),capture_output=True,text=True)
    if reject:
        assert proc.returncode and "Traceback" not in proc.stderr,proc
        return
    assert not proc.returncode,proc.stderr
    return json.loads(proc.stdout)

with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    for name in ("A","B"):
        (base/name).mkdir()
    sample=json.loads((skill/"references/insights.md").read_text().split("```json")[1].split("```")[0])
    insight=sample["insights"][0]
    assert call("insights")==[] and not (base/"vault").exists()
    call("add",data=sample,reject=True)
    call("enable")
    for invalid in ([],[{}],[insight]*2,[insight]*4,[dict(insight,next=" ")]):
        call("add",data=dict(sample,insights=invalid),reject=True)
    original=call("add",data=sample)
    assert call("add",data=sample)["duplicate"]
    assert not original["due"]
    ref=original["id"]
    assert call("insights","#"+str(ref))==call("insights","幂等性")
    assert call("insights")[0]["source"]==ref
    assert call("search","幂等性")["project"][0]["id"]==ref
    assert insight["learn"] in next((base/"vault").glob("projects/*/daily/*.md")).read_text()
    assert "growth" not in call("list")[0]
    report=call("report","--preview")["markdown"]
    assert insight["caution"] in report and "待核对" in report
    assert sample["open"] not in report.split("## 8.")[-1]
    assert call("familiar","add","幂等性")==call("familiar")
    call("enable",project="B")
    assert call("insights",project="B")==call("familiar",project="B")==[]
    reuse=dict(sample,key="refund",what="退款重试",insights=[dict(insight,reuse=ref,application="用户主动为退款请求分配操作编号")])
    call("add",data=reuse,project="B",reject=True)
    call("add",data=reuse)
    assert "实际复用" in call("report","--preview")["markdown"]
    check=dict(key="v1",ref=ref,state="符合",actual="新建通过",evidence="R2")
    call("verify",data=check)
    assert call("insights","#1")[0]["source"]==ref
    call("verify",data=dict(check,key="v2",state="不符",actual="并发重复",evidence="R3"))
    assert not call("insights","#1")
    assert call("add",data=reuse)["duplicate"]
    assert "实际复用" not in call("report","--preview")["markdown"]
    assert insight["learn"] not in call("report","--preview")["markdown"]
    new=dict(insight,learn="并发重试需保证检查与创建的原子性",basis="R3 并发重复")
    v3=call("verify",data=dict(check,key="v3",insights=[new]))
    assert call("insights","#1")[0]["source"]==v3["id"]
    assert len(call("insights"))==1
    assert new["learn"] in call("report","--preview")["markdown"]
    assert call("familiar","remove","幂等性")==[]
    call("pause")
    call("familiar","add","幂等性",reject=True)
    assert not call("report")["saved"]
    print("PASS: evidence, isolation, feedback, reuse, revision, withdrawal, reporting")
