import argparse, json, sys
from .core import (TEST_ORIGINS, parse_feed, vtt_candidates, is_valid_vtt,
                   classify_candidate, classify_episode, host_of, config_of)
from .fetch import http_get

def check_candidate(url, browser_results=None):
    server=http_get(url)
    server_ok=server["status"]==200
    valid=is_valid_vtt(server["body"]) if server_ok else False
    acao={}
    for origin in TEST_ORIGINS:
        r=http_get(url,origin=origin)
        acao[origin]=r["headers"].get("access-control-allow-origin")
    browser=None
    if browser_results is not None:
        browser=browser_results.get(url)
    cls=classify_candidate(server_ok,valid,acao,browser)
    return {"url":url,"host":host_of(url),"config":config_of(url),
            "server_status":server["status"],"final_url":server["final_url"],
            "content_type":server["headers"].get("content-type"),
            "valid_vtt":valid,"acao":acao,"browser":browser,"class":cls,
            "error":server["error"]}

def main(argv=None):
    ap=argparse.ArgumentParser(prog="caption-origin",
        description="Audit whether a podcast episode's declared WebVTT captions are readable by an anonymous third-party web player (CORS).")
    ap.add_argument("url",help="RSS feed URL, or a direct .vtt URL with --vtt")
    ap.add_argument("--vtt",action="store_true",help="treat URL as a direct WebVTT candidate")
    ap.add_argument("--browser",action="store_true",
                    help="also run real Chromium fetch from two local test origins (requires playwright)")
    ap.add_argument("--json",action="store_true")
    args=ap.parse_args(argv)
    if args.vtt:
        episodes=[{"title":"(direct VTT)","pub_date":"","candidates":[{"url":args.url}]}]
        feed_title=""
    else:
        r=http_get(args.url,max_bytes=20_000_000)
        if r["status"]!=200:
            print(f"feed fetch failed: {r['error']}",file=sys.stderr); return 2
        try:
            feed_title,feed_lang,eps=parse_feed(r["body"])
        except Exception as e:
            print(f"feed parse failed: {e}",file=sys.stderr); return 2
        episodes=[]
        for ep in eps:
            cands=vtt_candidates(ep,feed_lang)
            if cands:
                episodes.append({"title":ep["title"],"pub_date":ep["pub_date"],"candidates":cands})
                break
        if not episodes:
            print("no episode declares a same-language text/vtt transcript",file=sys.stderr); return 2
    ep=episodes[0]
    urls=[c["url"] for c in ep["candidates"]]
    browser_results=None; version=None
    if args.browser:
        try:
            from .browser_check import browser_fetch
            browser_results,version,_=browser_fetch(urls)
        except Exception as e:
            print(f"browser check unavailable: {e}",file=sys.stderr); return 2
    checks=[check_candidate(u,browser_results) for u in urls]
    verdict=classify_episode([c["class"] for c in checks])
    out={"feed":feed_title,"episode":ep["title"],"pub_date":ep["pub_date"],
         "chromium_version":version,"candidates":checks,"verdict":verdict}
    if args.json:
        print(json.dumps(out,indent=1))
    else:
        print(f"{feed_title} — {ep['title']}")
        for c in checks:
            print(f"  {c['url']}\n    server={c['server_status']} valid_vtt={c['valid_vtt']} "
                  f"acao={c['acao']} browser={c['browser']} class={c['class']}")
        print(f"verdict: {verdict}")
    if verdict=="strict_positive": return 1
    if verdict=="resolved": return 0
    return 2
if __name__=="__main__":
    sys.exit(main())
