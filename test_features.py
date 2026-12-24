"""Black-box tests. Every write goes into a temporary directory."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parent
PY = [sys.executable, "-B"]
CLI = PY + [str(ROOT/"dev-journal/scripts/journal.py")]


class Features(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.vault = self.base/"vault"
        for project in ("A", "B"):
            (self.base/project).mkdir()

    def call(self, *args, project="A", data=None, reject=False):
        result = subprocess.run(CLI + ["--root", str(self.base/project), *args],
            env=dict(os.environ, DEV_JOURNAL_HOME=str(self.vault)),
            capture_output=True, text=True, input=json.dumps(data))
        if reject:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def record(self, key, project="A", **extra):
        item = dict(topic="幂等性", basis="saved", learn="retry", caution="<script>alert(1)</script>",
                    next="test")
        item.update(extra)
        return self.call("add", project=project, data=dict(key=key, what=key, why="timeout",
            expect="once", check="count", actual="ok", insights=[item]))["id"]

    def test_preview_scope_revision_and_escaping(self):
        self.assertFalse(self.call("dashboard")["saved"])
        self.assertFalse(self.vault.exists())
        for p in ("A", "B"):
            self.call("enable",project=p)
        self.record("private-B",project="B")
        ref = self.record("order")
        self.record("refund",reuse=ref,application="retry-refund")
        view = self.call("dashboard")
        self.assertFalse(view["saved"])
        self.assertIn("retry-refund",view["html"])
        self.assertNotIn("private-B",view["html"])
        self.assertNotIn("<script>alert",view["html"])
        self.assertIn("&lt;script&gt;",view["html"])
        self.assertIn("private-B",self.call("dashboard","--all-projects")["html"])
        self.assertEqual(view["counts"]["reuse"],1)
        self.assertTrue(Path(self.call("dashboard","--save")["saved"]).exists())
        self.call("verify",data=dict(key="reset",ref=ref,state="不符",actual="race",evidence="R2"))
        current = self.call("dashboard")
        self.assertEqual(current["counts"]["reuse"],0)
        self.assertEqual(current["counts"]["insights"],0)
        self.assertIn("race",current["html"])
        self.call("pause")
        self.assertFalse(self.call("dashboard","--save")["saved"])

    def test_language_does_not_mutate_history_or_draft(self):
        self.call("enable")
        self.record("original")
        self.call("ask",data=dict(key="qa",latest=1,question="原因？"))
        before=self.call("review")
        self.call("language","en")
        self.assertIn("Weekly",self.call("report","--preview")["markdown"])
        self.assertIn("学习",self.call("report","--preview","--lang","zh")["markdown"])
        self.assertIn('lang="en"',self.call("dashboard")["html"])
        self.assertEqual(self.call("review"),before)
        self.assertEqual(self.call("language",project="B"),"zh")
        self.call("pause")
        self.call("language","zh",reject=True)

    def test_cross_week_and_legacy(self):
        self.call("enable")
        ref=self.record("first")
        self.record("second",reuse=ref,application="remembered")
        self.call("add",data=dict(key="plain",what="legacy",why="why",check="check",actual="unchanged",expect="ok"))
        with sqlite3.connect(self.vault/"history.sqlite3") as db:
            for i,raw in db.execute("select id,data from entries").fetchall():
                r=json.loads(raw)
                r["time"]=["2026-01-01","2026-03-01","2026-03-02"][i-1]
                db.execute("update entries set data=? where id=?",(json.dumps(r),i))
        report=self.call("dashboard","--until","2026-03-02","--days","2")
        self.assertEqual(report["counts"]["insights"],1)
        self.assertIn("remembered",report["html"])
        self.assertIn("legacy",report["html"])
        self.assertNotIn("remembered",self.call("dashboard","--until","2026-02-01")["html"])

    def test_reproducible_package(self):
        packages=[]
        for n in ("a","b"):
            dest=self.base/(n+".zip")
            proc=subprocess.run(PY+["package.py",str(dest)],cwd=ROOT,capture_output=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            packages.append(dest.read_bytes())
            with zipfile.ZipFile(dest) as z:
                self.assertIn("dev-journal/LICENSE",z.namelist())
                self.assertFalse(any(".." in name or "sqlite" in name for name in z.namelist()))
        self.assertEqual(*packages)

    def test_cross_language_reuse_and_revision_chain(self):
        self.call("enable")
        ref=self.record("order")
        second=self.record("refund",topic="Idempotency",reuse=ref,application="applied")
        self.record("cancel",reuse=second,application="again")
        self.assertEqual(self.call("dashboard")["counts"]["reuse"],2)
        self.call("verify",data=dict(key="bad",ref=ref,state="不符",actual="race",evidence="R2"))
        self.assertEqual(self.call("dashboard")["counts"]["insights"],0)
        self.call("dashboard","--days","0",reject=True)
        self.call("dashboard","--days","367",reject=True)

    def test_reject_unexpected_files(self):
        from package import build
        import shutil
        folder=self.base/"dev-journal"
        shutil.copytree(ROOT/"dev-journal",folder)
        shutil.copy(ROOT/"LICENSE",self.base)
        dest=self.base/"unsafe.zip"
        extra=folder/"history.sqlite3"
        extra.write_text("test")
        with self.assertRaises(ValueError):
            build(dest,self.base)
        extra.unlink()
        skill=folder/"SKILL.md"
        skill.unlink()
        with self.assertRaises(ValueError):
            build(dest,self.base)
        skill.symlink_to(self.base/"LICENSE")
        with self.assertRaises(ValueError):
            build(dest,self.base)
        self.assertFalse(dest.exists())

    def test_feedback_explicit_scoped_and_correctable(self):
        self.assertEqual(self.call("impact")["items"],[])
        self.assertFalse(self.vault.exists())
        self.call("enable")
        self.call("enable",project="B")
        ref=self.record("order")
        self.call("ask",data=dict(key="discussion",latest=ref,question="哪里有用？"))
        draft=self.call("review")
        feedback=dict(key="f1",source=ref,topic="幂等性",dimension="novelty",value="new")
        self.call("feedback",data=feedback,project="B",reject=True)
        self.call("feedback",data=dict(feedback,topic="other"),reject=True)
        self.call("feedback",data=dict(feedback,source=True),reject=True)
        self.call("feedback",data=dict(feedback,value="yes"),reject=True)
        self.call("feedback",data=dict(feedback,dialogue="raw"),reject=True)
        self.assertEqual(self.call("impact")["summary"]["unanswered"],1)
        self.call("feedback",data=feedback)
        self.assertTrue(self.call("feedback",data=feedback)["duplicate"])
        self.call("feedback",data=dict(feedback,value="known"),reject=True)
        self.call("feedback",data=dict(feedback,key="f2",value="known"))
        self.assertEqual(self.call("review"),draft)
        self.assertEqual(len(self.call("list")),1)
        stats=self.call("impact")["summary"]
        self.assertEqual((stats["new"],stats["known"],stats["unanswered"]),(0,1,0))
        self.assertEqual(self.call("impact",project="B")["items"],[])
        self.assertIn("已知",self.call("report","--preview")["markdown"])
        self.assertEqual(self.call("familiar"),[])
        self.call("pause")
        self.call("feedback",data=feedback,reject=True)
        self.call("resume")
        self.call("feedback",data=dict(feedback,key="f3",value="withdraw"))
        self.assertEqual(self.call("impact")["summary"]["unanswered"],1)
        self.assertEqual(len(self.call("impact","--history")["history"]),3)

    def test_feedback_needs_evidence_and_live_links(self):
        self.call("enable")
        ref=self.record("order")
        other=self.record("unrelated")
        warning=dict(key="r",source=ref,topic="幂等性",dimension="risk",value="caught")
        self.call("feedback",data=warning,reject=True)
        self.call("feedback",data=dict(warning,note="found <img src=x>"),reject=False)
        reuse=dict(key="app",source=ref,topic="幂等性",dimension="reuse",value="applied")
        self.call("feedback",data=reuse,reject=True)
        self.call("feedback",data=dict(reuse,target=other),reject=True)
        target=self.record("refund",topic="Idempotency",reuse=ref,application="refund test")
        self.call("feedback",data=dict(reuse,target=target))
        page=self.call("dashboard","--lang","en")
        self.assertIn("found &lt;img src=x&gt;",page["html"])
        self.assertNotIn("found <img",page["html"])
        self.assertIn("refund test",self.call("report","--lang","en","--preview")["markdown"])
        self.assertEqual(page["counts"]["work"],3)
        self.assertEqual(self.call("impact")["summary"]["applied"],1)
        self.call("verify",data=dict(key="drop",ref=target,state="不符",actual="failed",evidence="R1"))
        summary=self.call("impact")["summary"]
        self.assertEqual((summary["applied"],summary["caught"]),(0,1))
        self.call("verify",data=dict(key="drop2",ref=ref,state="不符",actual="failed",evidence="R2"))
        self.assertNotIn("found",self.call("dashboard")["html"])
        self.assertEqual(self.call("impact")["summary"]["caught"],0)
        self.call("feedback",data=dict(warning,key="late",note="old"),reject=True)

    def test_late_feedback_and_revision_cutoff(self):
        self.call("enable")
        ref=self.record("order")
        self.call("feedback",data=dict(key="late",source=ref,topic="幂等性",dimension="risk",
                                       value="caught",note="found risky double charge"))
        with sqlite3.connect(self.vault/"history.sqlite3") as db:
            raw=json.loads(db.execute("select data from entries").fetchone()[0])
            raw["time"]="2024-01-01"
            db.execute("update entries set data=?",(json.dumps(raw),))
        self.assertNotIn("double charge",self.call("report","--week","2024-01-01","--preview")["markdown"])
        self.assertIn("double charge",self.call("report","--preview")["markdown"])
        self.assertIn("double charge",self.call("dashboard","--days","1")["html"])
        self.assertEqual(self.call("impact","--days","1")["summary"]["caught"],1)
        self.assertEqual(self.call("impact","--until","2024-01-01")["summary"]["caught"],0)

    def test_feedback_binds_exact_topic_and_revision(self):
        self.call("enable")
        item=dict(topic="cache",basis="timing",learn="refresh",caution="delay",next="measure")
        ref=self.call("add",data=dict(key="a",what="prices",why="why",expect="fast",check="read",
            actual="done",insights=[item,dict(item,topic="inventory")]))["id"]
        answer=dict(key="rating",source=ref,topic="inventory",dimension="novelty",value="known")
        self.call("feedback",data=answer)
        result=self.call("impact")
        self.assertEqual(result["summary"]["novelty_unanswered"],1)
        self.assertEqual(result["summary"]["risk_unanswered"],2)
        self.assertEqual([i["topic"] for i in result["items"] if i["answers"]],["inventory"])
        self.call("verify",data=dict(key="v",ref=ref,state="符合",actual="ok",evidence="R4",
            insights=[dict(item,topic="inventory",learn="revised lesson")]))
        self.assertEqual(self.call("impact")["summary"]["known"],0)
        self.assertEqual(self.call("impact")["summary"]["unanswered"],1)
        self.call("feedback",data=dict(answer,key="stale"),reject=True)
        self.assertTrue(self.call("feedback",data=answer)["duplicate"])

    def test_demo(self):
        for _ in range(2):
            result=subprocess.run(PY+["demo.py",str(self.base/"demo.html")],cwd=ROOT,capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn("幂等性",(self.base/"demo.html").read_text())


if __name__=="__main__":
    unittest.main()
