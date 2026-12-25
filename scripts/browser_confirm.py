import json, random, sys
sys.path.insert(0,"src")
from caption_origin.browser_check import browser_fetch
from caption_origin.core import classify_candidate, classify_episode, BROWSER_ORIGINS
def main():
    rows=json.load(open("results/sample_checked.json"))
    strict=[r for r in rows if r["episode_class_header"]=="strict_positive"]
    resolved=[r for r in rows if r["episode_class_header"]=="resolved"]
    rng=random.Random(9402)
    sample_resolved=rng.sample(resolved,min(40,len(resolved)))
    targets=strict+sample_resolved
    urls=sorted({c["url"] for r in targets for c in r["checks"]})
    # positive control: a resolved ACAO:* candidate already in sample if present
    print("strict",len(strict),"resolved sample",len(sample_resolved),"urls",len(urls),flush=True)
    results,version,seen=browser_fetch(urls)
    out={"chromium_version":version,"browser_origins":list(BROWSER_ORIGINS),
         "results":results,"proxy_seen":seen,
         "strict_feed_urls":[r["feed_url"] for r in strict],
         "resolved_sample_feed_urls":[r["feed_url"] for r in sample_resolved]}
    json.dump(out,open("results/browser_confirm.json","w"),indent=1)
    # reclassify
    for r in targets:
        for c in r["checks"]:
            c["browser"]=results.get(c["url"])
            acao={k:v for k,v in c["acao"].items()}
            c["class_browser"]=classify_candidate(c["server_status"]==200,c["valid_vtt"],acao,c["browser"])
        r["episode_class_browser"]=classify_episode([c["class_browser"] for c in r["checks"]])
    json.dump(targets,open("results/browser_targets.json","w"),indent=1)
    import collections
    print("strict browser",collections.Counter(r["episode_class_browser"] for r in strict))
    print("resolved browser",collections.Counter(r["episode_class_browser"] for r in sample_resolved))
    print("chromium",version)
if __name__=="__main__": main()
