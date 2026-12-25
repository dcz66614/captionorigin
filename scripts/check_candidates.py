import json,sys,collections,threading
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0,"src")
from caption_origin.cli import check_candidate
from caption_origin.core import classify_episode
def work(r):
    checks=[check_candidate(c["url"]) for c in r["candidates"]]
    r2=dict(r); r2["checks"]=checks
    r2["episode_class_header"]=classify_episode([c["class"] for c in checks])
    return r2
def run(infile,outfile):
    rows=[json.loads(l) for l in open(infile) if json.loads(l)["class"]=="declared_vtt"]
    out=[]; n=0
    with ThreadPoolExecutor(max_workers=32) as ex:
        for fut in as_completed([ex.submit(work,r) for r in rows]):
            out.append(fut.result()); n+=1
            if n%100==0: print(n,flush=True)
    out.sort(key=lambda r:r["feed_url"])
    json.dump(out,open(outfile,"w"),indent=1)
    print(collections.Counter(r["episode_class_header"] for r in out))
    print("strict configs",collections.Counter(c["config"] for r in out if r["episode_class_header"]=="strict_positive" for c in r["checks"]))
if __name__=="__main__": run(sys.argv[1],sys.argv[2])
