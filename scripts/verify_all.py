import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
s=json.loads((ROOT/"results/summary.json").read_text())
errors=[]
def chk(c,m):
    if not c: errors.append(m)
chk(s["eligible"]+s["not_eligible"]==s["checked_declared"],"checked closure")
chk(sum(s["sample_scan_counts"].values())==s["sample_scanned"],"scan closure")
chk(abs(s["headline_pct"]-round(100*s["strict"]/s["eligible"],2))<0.011,"headline pct")
chk(s["browser"]["strict_confirmed"]==s["strict"],"all strict browser confirmed")
chk(s["browser"]["resolved_confirmed"]>=20,"resolved browser sample")
for f in ["README.md","RESULTS_SUMMARY.md","paper/paper.tex"]:
    t=(ROOT/f).read_text()
    for n in [f'{s["headline_pct"]:.2f}',str(s["eligible"]),str(s["strict"])]:
        chk(n in t,f"{f} missing {n}")
tex=(ROOT/"paper/paper.tex").read_text()
for key in re.findall(r"\\bibitem\{([^}]+)\}",tex):
    chk(any(key in g.split(",") for g in re.findall(r"\\cite\{([^}]+)\}",tex)),f"uncited {key}")
# unescaped % guard (allow \%)
for i,line in enumerate(tex.splitlines(),1):
    stripped=line.replace("\\%","")
    if "%" in stripped and not stripped.lstrip().startswith("%"):
        errors.append(f"unescaped % line {i}")
audit=json.loads((ROOT/"results/manual_audit.json").read_text())
chk(audit["agree"]==audit["n"] and audit["n"]>=40,"audit")
notes=[c["note"] for c in audit["cases"]]
chk(len(set(notes))==len(notes),"audit notes unique")
if errors:
    print("FAIL"); [print("-",e) for e in errors]; sys.exit(1)
print("verify_all ALL PASS")
