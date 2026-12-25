import json,random
checked=json.load(open("results/sample_checked.json"))
scan=[json.loads(l) for l in open("data/sample_scan.jsonl")]
rng=random.Random(9404)
def take(rows,n): return rng.sample(rows,min(n,len(rows)))
sel=[]
sel+= [("strict",r) for r in take([r for r in checked if r["episode_class_header"]=="strict_positive"],15)]
sel+= [("resolved",r) for r in take([r for r in checked if r["episode_class_header"]=="resolved"],15)]
sel+= [("not_eligible",r) for r in take([r for r in checked if r["episode_class_header"]=="not_eligible"],5)]
sel+= [("no_vtt",r) for r in take([r for r in scan if r["class"]=="no_vtt_declared"],10)]
out=[]
for cls,r in sel:
    out.append({"audit_class":cls,"name":r.get("name"),"feed_url":r["feed_url"],
                "episode":r.get("episode_title"),"pub_date":r.get("pub_date"),
                "candidates":r.get("candidates"),"checks":r.get("checks"),
                "other_transcript_types":r.get("other_transcript_types"),
                "feed_language":r.get("feed_language")})
json.dump(out,open("results/audit_cases.json","w"),indent=1)
print(len(out))
for i,c in enumerate(out):
    print(i,c["audit_class"],(c["name"] or "")[:45],"|",(c["episode"] or "")[:45],"|",
          [(x["config"],x["class"],x["acao"]) for x in (c["checks"] or [])])
