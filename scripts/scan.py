import json, random, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0,"src")
from caption_origin.core import parse_feed, vtt_candidates, host_of, registrableish
from caption_origin.fetch import http_get
from caption_origin.cli import check_candidate
from caption_origin.core import classify_episode

def scan_feed(f):
    r=http_get(f["feed_url"],timeout=18,max_bytes=4_000_000)
    rec={**{k:f[k] for k in ("collection_id","name","feed_url","genre")},
         "feed_host":host_of(r["final_url"]),"feed_status":r["status"],
         "feed_error":r["error"],"truncated":r["truncated"],"class":"feed_unreadable"}
    if r["status"]!=200: return rec
    try:
        title,lang,eps=parse_feed(r["body"])
    except Exception as e:
        # Truncated/oversized feed: regex-extract complete item blocks from
        # the fetched prefix (latest items come first in podcast feeds).
        text=r["body"].decode("utf-8","ignore")
        lang_m=re.search(r"<language>([^<]+)</language>",text)
        lang=lang_m.group(1).strip() if lang_m else ""
        title_m=re.search(r"<title>(?:<!\[CDATA\[)?([^<\]]+)",text)
        title=title_m.group(1).strip() if title_m else ""
        eps=[]
        for block in re.findall(r"<item[ >].*?</item>",text,re.S):
            ep={"title":"","pub_date":"","guid":"","transcripts":[]}
            tm=re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>",block,re.S)
            if tm: ep["title"]=re.sub(r"<[^>]+>","",tm.group(1)).strip()
            pm=re.search(r"<pubDate>([^<]+)</pubDate>",block)
            if pm: ep["pub_date"]=pm.group(1).strip()
            for tm2 in re.finditer(r"<(?:[\w-]+:)?transcript\s+([^>]*?)/?>",block):
                attrs=dict(re.findall(r'(\w+)="([^"]*)"',tm2.group(1)))
                ep["transcripts"].append({"url":attrs.get("url",""),"type":attrs.get("type","").lower(),
                                          "language":attrs.get("language",""),"rel":attrs.get("rel","")})
            eps.append(ep)
        if not eps:
            rec["class"]="feed_parse_error"; rec["feed_error"]=str(e)[:160]; return rec
        rec["parse_fallback"]="regex_prefix"
    rec["feed_title"]=title; rec["feed_language"]=lang; rec["n_items"]=len(eps)
    rec["any_transcript"]=any(ep["transcripts"] for ep in eps)
    rec["any_vtt"]=any(t["type"].split(";")[0].strip()=="text/vtt" for ep in eps for t in ep["transcripts"])
    for ep in eps:
        cands=vtt_candidates(ep,lang)
        if cands:
            rec["episode_title"]=ep["title"][:200]; rec["pub_date"]=ep["pub_date"]
            rec["candidates"]=[{"url":c["url"],"language":c["language"],"rel":c["rel"]} for c in cands]
            rec["other_transcript_types"]=sorted({t["type"] for t in ep["transcripts"] if t["type"].split(";")[0].strip()!="text/vtt"})
            rec["class"]="declared_vtt"
            return rec
    rec["class"]="no_vtt_declared"
    return rec

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else "pilot"
    frame=json.load(open("data/frame.json"))["feeds"]
    if mode=="pilot":
        rng=random.Random(9401); sample=rng.sample(frame,300)
    elif mode=="sample":
        sample=json.load(open("data/sample_feeds.json"))
    else:
        sample=frame
    out=f"data/{mode}_scan.jsonl"
    done=set()
    try:
        for line in open(out): done.add(json.loads(line)["feed_url"])
    except FileNotFoundError: pass
    todo=[f for f in sample if f["feed_url"] not in done]
    print(mode,"sample",len(sample),"todo",len(todo),flush=True)
    lock=threading.Lock(); n=0
    with open(out,"a") as fh, ThreadPoolExecutor(max_workers=32) as ex:
        futs={ex.submit(scan_feed,f):f for f in todo}
        for fut in as_completed(futs):
            rec=fut.result()
            with lock:
                fh.write(json.dumps(rec)+"\n"); fh.flush(); n+=1
                if n%200==0: print(n,flush=True)
    print("done",n)
if __name__=="__main__": main()
