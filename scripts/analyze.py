import json, collections, sys, email.utils, datetime
sys.path.insert(0,"src")
from caption_origin.core import wilson, config_of
def pct(k,n): return round(100*k/n,2) if n else None
def main():
    scan=[json.loads(l) for l in open("data/sample_scan.jsonl")]
    # dedup by feed_url keep last
    by={}
    for r in scan: by[r["feed_url"]]=r
    scan=list(by.values())
    assert len(scan)==2500, len(scan)
    sample_feeds=json.load(open("data/sample_feeds.json"))
    assert {r["feed_url"] for r in scan}=={f["feed_url"] for f in sample_feeds}, "scan/sample mismatch (seed 9403)"
    checked=json.load(open("results/sample_checked.json"))
    browser=json.load(open("results/browser_targets.json"))
    bmap={r["feed_url"]:r for r in browser}
    pilot_scan=[json.loads(l) for l in open("data/pilot_scan.jsonl")]
    pilot_checked=json.load(open("results/pilot_checked.json"))
    frame=json.load(open("data/frame.json"))
    scan_counts=collections.Counter(r["class"] for r in scan)
    eligible=[r for r in checked if r["episode_class_header"] in ("strict_positive","resolved")]
    strict=[r for r in checked if r["episode_class_header"]=="strict_positive"]
    resolved=[r for r in checked if r["episode_class_header"]=="resolved"]
    not_elig=[r for r in checked if r["episode_class_header"]=="not_eligible"]
    # browser confirmation
    strict_browser=[bmap[r["feed_url"]] for r in strict if r["feed_url"] in bmap]
    strict_confirmed=sum(1 for r in strict_browser if r["episode_class_browser"]=="strict_positive")
    resolved_sample=[r for r in browser if r["episode_class_header"]=="resolved"]
    resolved_confirmed=sum(1 for r in resolved_sample if r["episode_class_browser"]=="resolved")
    # config decomposition (episode config = config of first eligible candidate;
    # strict episodes: all candidates blocked, use first)
    def ep_config(r):
        # Recompute with current core (multi-tenant rules may have been
        # corrected since collection). Resolved episodes are attributed
        # to a readable candidate, strict to the first blocked candidate.
        for want in ("cors_readable_header","cors_blocked_header"):
            for c in r["checks"]:
                if c["class"]==want: return config_of(c["url"])
        return config_of(r["checks"][0]["url"]) if r["checks"] else "unknown"
    OPERATOR={"pythonbytes.fm":"talkpython.fm (incl. pythonbytes.fm)",
              "talkpython.fm":"talkpython.fm (incl. pythonbytes.fm)"}
    def ep_operator(r): return OPERATOR.get(ep_config(r),ep_config(r))
    cfg_elig=collections.Counter(ep_config(r) for r in eligible)
    cfg_strict=collections.Counter(ep_config(r) for r in strict)
    configs=[]
    for cfg,n in cfg_elig.most_common():
        k=cfg_strict.get(cfg,0)
        configs.append({"config":cfg,"eligible":n,"strict":k,"rate_pct":pct(k,n)})
    largest=configs[0] if configs else None
    # leave largest strict config out
    if cfg_strict:
        top_cfg,top_k=cfg_strict.most_common(1)[0]
        loo_n=len(eligible)-cfg_elig[top_cfg]; loo_k=len(strict)-top_k
    else:
        top_cfg=None; loo_n=len(eligible); loo_k=len(strict)
    cfg_rates=[c["rate_pct"]/100 for c in configs if c["eligible"]>=5]
    # recency
    cutoff=datetime.datetime(2026,12,25,tzinfo=datetime.timezone.utc)-datetime.timedelta(days=90)
    def recent(r):
        try:
            d=email.utils.parsedate_to_datetime(r.get("pub_date",""))
            return d>=cutoff
        except Exception: return False
    rec_elig=[r for r in eligible if recent(r)]; rec_strict=[r for r in strict if recent(r)]
    # alternative formats among strict
    alt=sum(1 for r in strict if r.get("other_transcript_types"))
    # declaration manski: unknown = unreadable+parse error
    unknown=scan_counts.get("feed_unreadable",0)+scan_counts.get("feed_parse_error",0)
    declared=scan_counts.get("declared_vtt",0)
    lo,hi=wilson(len(strict),len(eligible))
    summary={
      "project":"P094 CaptionOrigin","date":"2026-12-25",
      "frame":{"feeds":len(frame["feeds"]),"source":frame["source"],"charts_attempted":frame["charts_attempted"],"unique_chart_ids":frame["unique_chart_ids"]},
      "pilot":{"sample":len(pilot_scan),"scan_counts":dict(collections.Counter(r["class"] for r in pilot_scan)),
               "eligible":sum(1 for r in pilot_checked if r["episode_class_header"] in ("strict_positive","resolved")),
               "strict_header":sum(1 for r in pilot_checked if r["episode_class_header"]=="strict_positive"),
               "strict_configs":dict(collections.Counter(c["config"] for r in pilot_checked if r["episode_class_header"]=="strict_positive" for c in r["checks"]))},
      "sample_scan_counts":dict(scan_counts),"sample_scanned":len(scan),
      "declaration_rate_pct":pct(declared,len(scan)),
      "declaration_manski_pct":[pct(declared,len(scan)),pct(declared+unknown,len(scan))],
      "sample":{"n":2500,"seed":9403,"frame_feeds":len(frame["feeds"])},"checked_declared":len(checked),"eligible":len(eligible),"strict":len(strict),
      "resolved":len(resolved),"not_eligible":len(not_elig),
      "headline_pct":pct(len(strict),len(eligible)),
      "headline_wilson95_pct":[round(100*lo,2),round(100*hi,2)],
      "browser":{"chromium_version":json.load(open("results/browser_confirm.json"))["chromium_version"],"strict_confirmed":strict_confirmed,"strict_total":len(strict),
                 "resolved_sample":len(resolved_sample),"resolved_confirmed":resolved_confirmed},
      "configs":configs,
      "strict_configs":dict(cfg_strict),
      "leave_largest_strict_config_out":{"config":top_cfg,"strict":loo_k,"eligible":loo_n,"rate_pct":pct(loo_k,loo_n)},
      "config_equal_mean_pct_ge5":round(100*sum(cfg_rates)/len(cfg_rates),2) if cfg_rates else None,
      "config_equal_n_ge5":len(cfg_rates),
      "recent_90d":{"eligible":len(rec_elig),"strict":len(rec_strict),"rate_pct":pct(len(rec_strict),len(rec_elig))},
      "strict_with_alternative_format":alt,
      "strict_operators":dict(collections.Counter(ep_operator(r) for r in strict)),
      "operator_eligible":{op:sum(1 for r in eligible if ep_operator(r)==op)
                           for op in sorted({ep_operator(r) for r in strict})},
      "parse_fallback_rows":sum(1 for r in scan if r.get("parse_fallback")),
      "audit":{"n":json.load(open("results/manual_audit.json"))["n"],
               "agree":json.load(open("results/manual_audit.json"))["agree"],
               "classes":dict(collections.Counter(c["audit_class"] for c in json.load(open("results/manual_audit.json"))["cases"]))},
      "strict_examples":[{"name":r["name"],"episode":r.get("episode_title",""),"pub_date":r.get("pub_date",""),
                           "feed_url":r["feed_url"],"config":ep_config(r),
                           "candidate_urls":[c["url"] for c in r["checks"]]} for r in strict[:30]],
      "composition_check":{"eligible_plus_not":len(eligible)+len(not_elig),"checked":len(checked),
                           "scan_sum":sum(scan_counts.values())},
    }
    json.dump(summary,open("results/summary.json","w"),indent=1)
    print(json.dumps({k:summary[k] for k in ("sample_scan_counts","eligible","strict","headline_pct","headline_wilson95_pct","strict_configs","leave_largest_strict_config_out","browser","recent_90d")},indent=1))
if __name__=="__main__": main()
