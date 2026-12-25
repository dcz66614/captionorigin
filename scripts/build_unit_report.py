import subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
r=subprocess.run([sys.executable,"-m","pytest","tests","-v"],cwd=ROOT,capture_output=True,text=True)
out=r.stdout+r.stderr
v=subprocess.run([sys.executable,"scripts/verify_all.py"],cwd=ROOT,capture_output=True,text=True)
parts=["# UNIT_TEST_REPORT — P094 CaptionOrigin\n",f"```\n{out.strip()}\n```\n",
       f"\n## verify_all.py output\n\n```\n{(v.stdout+v.stderr).strip()}\n```\n"]
for rel in ["tests/test_core.py","tests/test_cli.py","tests/test_browser.py",
            "scripts/verify_all.py","src/caption_origin/fetch.py",
            "src/caption_origin/browser_check.py"]:
    parts.append(f"\n## {rel}\n\n```python\n{(ROOT/rel).read_text()}```\n")
parts.append("\n## results/manual_audit.json\n\n```json\n"+(ROOT/"results/manual_audit.json").read_text()+"```\n")
(ROOT/"UNIT_TEST_REPORT.md").write_text("".join(parts))
sys.exit(r.returncode or v.returncode)
print(out.strip().splitlines()[-1] if out.strip() else "no output")
sys.exit(r.returncode)
