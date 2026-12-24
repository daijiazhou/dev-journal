"""Build a deterministic install ZIP from the release allowlist. Python 3.9+."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
import os
import json

ROOT = Path(__file__).resolve().parent
FILES = ("SKILL.md", "agents/openai.yaml", "references/usage.md", "references/insights.md",
         "scripts/impact.py", "scripts/dashboard.py", "scripts/growth.py", "scripts/journal.py", "scripts/setup_project.py")


def build(dest, root=ROOT):
    folder = root/"dev-journal"
    actual = set()
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError("Symlink in skill")
        if path.is_file() and not (path.name==".DS_Store" or
                                   (path.parent.name=="__pycache__" and path.suffix==".pyc")):
            actual.add(path.relative_to(folder).as_posix())
    if folder.is_symlink() or actual!=set(FILES) or (root/"LICENSE").is_symlink():
        raise ValueError("Check release files: "+str(actual.symmetric_difference(FILES)))
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        bundle=base/"dev-journal.zip"
        with zipfile.ZipFile(bundle,"w") as package:
            for name in sorted((*FILES,"LICENSE")):
                data=((root if name=="LICENSE" else folder)/name).read_bytes()
                info=zipfile.ZipInfo("dev-journal/"+name)
                info.create_system=3
                info.external_attr=0o100644 << 16
                package.writestr(info,data)
        with zipfile.ZipFile(bundle) as archive:
            archive.extractall(base)
        (base/"project").mkdir()
        def run(*args, data=None):
            return json.loads(subprocess.check_output(
                [sys.executable,"-B",str(base/"dev-journal/scripts/journal.py"),
                 "--root",str(base/"project"),*args],input=json.dumps(data),text=True,
                env=dict(os.environ,DEV_JOURNAL_HOME=str(base/"vault"))))
        if run("status")["active"] or not run("enable")["active"]:
            raise ValueError("Unexpected workspace status")
        example=(base/"dev-journal/references/insights.md").read_text(encoding="utf-8")
        run("add",data=json.loads(example.split("```json")[1].split("```")[0]))
        item=run("insights")[0]
        run("feedback",data=dict(key="sample",source=item["source"],topic=item["topic"],
                                 dimension="novelty",value="known"))
        if run("impact")["summary"]["known"]!=1:
            raise ValueError("Feedback smoke test failed")
        if not run("insights") or run("report","--preview")["saved"] or not run("pause")["paused"]:
            raise ValueError("Journal smoke test failed")
        if run("dashboard","--save")["saved"]:
            raise ValueError("Paused workspace wrote a report")
        content=bundle.read_bytes()
    with dest.open("xb") as f:
        f.write(content)
    return hashlib.sha256(content).hexdigest()


if __name__=="__main__":
    output=Path(sys.argv[1] if len(sys.argv)>1 else "dev-journal.zip")
    print(build(output),output.name)
