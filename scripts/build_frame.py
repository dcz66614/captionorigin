import json, urllib.request, urllib.parse, time, sys
sys.path.insert(0,"src")
from caption_origin.fetch import http_get
COUNTRIES=["us","gb","ca","au","ie","nz","de","fr","es","it","nl","br","mx","ar","co","jp","in","se","no","dk"]
GENRES_US=[1301,1303,1304,1305,1309,1310,1311,1314,1315,1318,1321,1323,1324,1325,1487,1488,1489,1490,1492,1493,1494,1495,1496,1497,1498,1499,1500,1501,1502,1503,1504,1505]
def get_json(url):
    r=http_get(url,timeout=30,max_bytes=5_000_000)
    if r["status"]!=200: return None
    try: return json.loads(r["body"])
    except Exception: return None
def main():
    entries={}  # collectionId -> {name, charts[]}
    charts=[]
    for cc in COUNTRIES:
        charts.append((f"{cc}-overall",f"https://itunes.apple.com/{cc}/rss/toppodcasts/limit=200/json"))
    for g in GENRES_US:
        charts.append((f"us-genre-{g}",f"https://itunes.apple.com/us/rss/toppodcasts/limit=200/genre={g}/json"))
    for label,url in charts:
        d=get_json(url); time.sleep(0.2)
        if not d: print("chart fail",label); continue
        for e in d.get("feed",{}).get("entry",[]):
            cid=e.get("id",{}).get("attributes",{}).get("im:id")
            name=e.get("im:name",{}).get("label","")
            if cid:
                entries.setdefault(cid,{"collection_id":cid,"name":name,"charts":[]})["charts"].append(label)
    print("unique chart ids",len(entries))
    ids=list(entries)
    feeds=[]
    for i in range(0,len(ids),100):
        batch=ids[i:i+100]
        url="https://itunes.apple.com/lookup?"+urllib.parse.urlencode({"id":",".join(batch),"entity":"podcast"})
        d=get_json(url); time.sleep(0.3)
        if not d: print("lookup fail",i); continue
        for r in d.get("results",[]):
            if r.get("feedUrl"):
                e=entries.get(str(r.get("collectionId")),{})
                feeds.append({"collection_id":str(r.get("collectionId")),
                              "name":r.get("collectionName",""),"feed_url":r["feedUrl"],
                              "artist":r.get("artistName",""),"charts":e.get("charts",[]),
                              "genre":r.get("primaryGenreName","")})
    # dedup by feed_url
    seen={}; 
    for f in feeds: seen.setdefault(f["feed_url"],f)
    feeds=sorted(seen.values(),key=lambda x:x["feed_url"])
    out={"built_at":"2026-12-25","source":"Apple Podcasts top-podcast charts (20 country overall + US genre), iTunes lookup feedUrl",
         "charts_attempted":len(charts),"unique_chart_ids":len(entries),"feeds":feeds}
    json.dump(out,open("data/frame.json","w"),indent=1)
    print("feeds",len(feeds))
if __name__=="__main__": main()
