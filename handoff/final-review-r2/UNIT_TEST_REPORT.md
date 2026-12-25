# UNIT_TEST_REPORT — P094 CaptionOrigin
```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
cachedir: .pytest_cache
rootdir: /home/hatch/workspace/p094-establishment
configfile: pyproject.toml
collecting ... collected 19 items

tests/test_browser.py::test_proxy_does_not_follow_redirects PASSED       [  5%]
tests/test_cli.py::test_cli_no_vtt PASSED                                [ 10%]
tests/test_cli.py::test_cli_feed_fail PASSED                             [ 15%]
tests/test_cli.py::test_cli_direct_vtt_blocked PASSED                    [ 21%]
tests/test_cli.py::test_cli_direct_vtt_resolved PASSED                   [ 26%]
tests/test_cli.py::test_cli_json PASSED                                  [ 31%]
tests/test_core.py::test_parse_and_candidates PASSED                     [ 36%]
tests/test_core.py::test_valid_vtt PASSED                                [ 42%]
tests/test_core.py::test_acao PASSED                                     [ 47%]
tests/test_core.py::test_classify_candidate_header PASSED                [ 52%]
tests/test_core.py::test_classify_candidate_browser PASSED               [ 57%]
tests/test_core.py::test_classify_episode_fallback PASSED                [ 63%]
tests/test_core.py::test_config_grouping PASSED                          [ 68%]
tests/test_core.py::test_wilson PASSED                                   [ 73%]
tests/test_core.py::test_config_of_s3_path_bucket PASSED                 [ 78%]
tests/test_core.py::test_acao_multi_value_rejected PASSED                [ 84%]
tests/test_core.py::test_cachefly_tenant PASSED                          [ 89%]
tests/test_core.py::test_browser_indeterminate PASSED                    [ 94%]
tests/test_core.py::test_valid_vtt_timestamp_required PASSED             [100%]

============================== 19 passed in 0.13s ==============================
```

## verify_all.py output

```
verify_all ALL PASS
```

## tests/test_core.py

```python
import sys; sys.path.insert(0,"src")
from caption_origin.core import *
FEED=b'''<?xml version="1.0"?><rss xmlns:podcast="https://podcastindex.org/namespace/1.0"><channel>
<title>Show</title><language>en-us</language>
<item><title>Ep1</title><pubDate>Mon, 01 Dec 2026 00:00:00 GMT</pubDate>
<podcast:transcript url="https://a.example/ep.vtt" type="text/vtt" language="en"/>
<podcast:transcript url="https://a.example/ep-es.vtt" type="text/vtt" language="es"/>
<podcast:transcript url="https://a.example/ep.txt" type="text/plain"/>
<podcast:transcript url="https://b.example/ep.vtt" type="text/vtt"/></item>
<item><title>Ep0</title></item></channel></rss>'''
def test_parse_and_candidates():
    title,lang,eps=parse_feed(FEED)
    assert title=="Show" and lang=="en-us" and len(eps)==2
    urls=[c["url"] for c in vtt_candidates(eps[0],lang)]
    assert urls==["https://a.example/ep.vtt","https://b.example/ep.vtt"]
def test_valid_vtt():
    assert is_valid_vtt(b"WEBVTT\n\n00:00.000 --> 00:01.000\nHi")
    assert is_valid_vtt(b"\xef\xbb\xbfWEBVTT - title\n\n00:00.000 --> 00:01.000\nHi")
    assert not is_valid_vtt(b"hello --> world")
    assert not is_valid_vtt(b"WEBVTT\n\nno cues")
    assert not is_valid_vtt(b"")
def test_acao():
    assert acao_allows("*","https://example.com")
    assert acao_allows("https://example.com","https://example.com")
    assert not acao_allows("https://other.example","https://example.com")
    assert not acao_allows(None,"https://example.com")
    assert not acao_allows("","https://example.com")
def test_classify_candidate_header():
    assert classify_candidate(True,True,{o:None for o in TEST_ORIGINS})=="cors_blocked_header"
    assert classify_candidate(True,True,{TEST_ORIGINS[0]:"*",TEST_ORIGINS[1]:None})=="cors_readable_header"
    assert classify_candidate(False,False,{})=="server_unreadable"
    assert classify_candidate(True,False,{})=="invalid_vtt"
def test_classify_candidate_browser():
    blocked={o:False for o in BROWSER_ORIGINS}; ok={BROWSER_ORIGINS[0]:True,BROWSER_ORIGINS[1]:False}
    assert classify_candidate(True,True,{o:None for o in TEST_ORIGINS},blocked)=="cors_blocked_browser"
    assert classify_candidate(True,True,{o:None for o in TEST_ORIGINS},ok)=="cors_readable_browser"
    assert classify_candidate(True,True,{o:"*" for o in TEST_ORIGINS},blocked)=="header_browser_disagree"
def test_classify_episode_fallback():
    assert classify_episode(["cors_blocked_browser","cors_readable_browser"])=="resolved"
    assert classify_episode(["cors_blocked_browser","invalid_vtt"])=="strict_positive"
    assert classify_episode(["invalid_vtt","server_unreadable"])=="not_eligible"
    assert classify_episode(["header_browser_disagree"])=="indeterminate"
def test_config_grouping():
    assert registrableish("share.transistor.fm")=="transistor.fm"
    assert registrableish("f.prxu.org")=="prxu.org"
    assert registrableish("mybucket.s3.amazonaws.com")=="mybucket.s3.amazonaws.com"
    assert registrableish("example.com")=="example.com"
def test_wilson():
    lo,hi=wilson(0,10); assert lo==0.0 and 0.2<hi<0.35
    lo,hi=wilson(5,10); assert lo<0.5<hi
def test_config_of_s3_path_bucket():
    assert config_of("https://s3.us-east-2.amazonaws.com/pod-public-transcripts/x.vtt")=="pod-public-transcripts.s3.us-east-2.amazonaws.com"
    assert config_of("https://www.buzzsprout.com/1/transcript.vtt")=="buzzsprout.com"
def test_acao_multi_value_rejected():
    assert not acao_allows("*, *","https://example.com")
    assert not acao_allows("https://example.com, https://example.org","https://example.com")
def test_cachefly_tenant():
    assert registrableish("backbeat.cachefly.net")=="backbeat.cachefly.net"
    assert config_of("https://backbeat.cachefly.net/x.vtt")=="backbeat.cachefly.net"
def test_browser_indeterminate():
    none={BROWSER_ORIGINS[0]:None,BROWSER_ORIGINS[1]:False}
    assert classify_candidate(True,True,{o:None for o in TEST_ORIGINS},none)=="indeterminate_browser"
    assert classify_episode(["indeterminate_browser"])=="indeterminate"
def test_valid_vtt_timestamp_required():
    assert not is_valid_vtt(b"WEBVTT\n\na --> b\nHi")
```

## tests/test_cli.py

```python
import sys; sys.path.insert(0,"src")
from caption_origin import cli
def test_cli_no_vtt(monkeypatch):
    monkeypatch.setattr(cli,"http_get",lambda url,**k:{"status":200,"body":b"<rss><channel><title>x</title></channel></rss>","error":None,"headers":{},"final_url":url})
    assert cli.main(["https://example.com/feed.xml"])==2
def test_cli_feed_fail(monkeypatch):
    monkeypatch.setattr(cli,"http_get",lambda url,**k:{"status":404,"body":b"","error":"HTTP 404","headers":{},"final_url":url})
    assert cli.main(["https://example.com/feed.xml"])==2
def test_cli_direct_vtt_blocked(monkeypatch,capsys):
    def fake(url,origin=None,**k):
        return {"status":200,"body":b"WEBVTT\n\n00:00.000 --> 00:01.000\nHi","error":None,
                "headers":{"content-type":"text/vtt"},"final_url":url}
    monkeypatch.setattr(cli,"http_get",fake)
    assert cli.main(["--vtt","https://a.example/ep.vtt"])==1
    assert "strict_positive" in capsys.readouterr().out
def test_cli_direct_vtt_resolved(monkeypatch):
    def fake(url,origin=None,**k):
        h={"content-type":"text/vtt"}
        if origin: h["access-control-allow-origin"]="*"
        return {"status":200,"body":b"WEBVTT\n\n00:00.000 --> 00:01.000\nHi","error":None,"headers":h,"final_url":url}
    monkeypatch.setattr(cli,"http_get",fake)
    assert cli.main(["--vtt","https://a.example/ep.vtt"])==0
def test_cli_json(monkeypatch,capsys):
    import json as _json
    def fake(url,origin=None,**k):
        return {"status":200,"body":b"WEBVTT\n\n00:00.000 --> 00:01.000\nHi","error":None,
                "headers":{"content-type":"text/vtt"},"final_url":url}
    monkeypatch.setattr(cli,"http_get",fake)
    assert cli.main(["--vtt","--json","https://a.example/ep.vtt"])==1
    assert _json.loads(capsys.readouterr().out)["verdict"]=="strict_positive"
```

## tests/test_browser.py

```python
import sys; sys.path.insert(0,"src")
from caption_origin.browser_check import _NoRedirect
def test_proxy_does_not_follow_redirects():
    h=_NoRedirect()
    assert h.redirect_request(None,None,301,"Moved",{},"https://x.example/") is None
```

## scripts/verify_all.py

```python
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
```

## src/caption_origin/fetch.py

```python
import urllib.request, urllib.error
UA = "caption-origin/0.1 (research; anonymous CORS audit)"
def http_get(url, origin=None, timeout=25, max_bytes=8_000_000):
    headers = {"User-Agent": UA, "Accept": "*/*"}
    if origin: headers["Origin"] = origin
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(max_bytes+1)
            return {"status": r.status, "final_url": r.geturl(),
                    "headers": {k.lower(): v for k,v in r.headers.items()},
                    "body": body[:max_bytes], "truncated": len(body) > max_bytes,
                    "error": None}
    except urllib.error.HTTPError as e:
        try: body = e.read(max_bytes)
        except Exception: body = b""
        return {"status": e.code, "final_url": e.geturl(),
                "headers": {k.lower(): v for k,v in e.headers.items()} if e.headers else {},
                "body": body, "truncated": False, "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"status": None, "final_url": url, "headers": {}, "body": b"",
                "truncated": False, "error": f"{type(e).__name__}: {e}"[:200]}
```

## src/caption_origin/browser_check.py

```python
"""Real-Chromium cross-origin fetch check.

The VM egress proxy refuses direct Chromium CONNECT tunnels, so Chromium
is pointed at a local TLS-terminating forward proxy: it fetches the real
upstream response (preserving the browser's Origin header) and returns
status/headers/body verbatim.  Chromium itself enforces CORS on that
response, which is the behaviour under test.  Route-interception
fulfilment was rejected because it bypasses CORS.  Server-side
Origin-header checks against https://example.com/.org corroborate the
Access-Control-Allow-Origin values the browser saw.
"""
import http.server, os, socket, ssl, subprocess, tempfile, threading
import urllib.request, urllib.error
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # Return 3xx verbatim so Chromium itself follows the chain and
    # applies CORS (and Origin handling) at every hop.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None
_OPENER = urllib.request.build_opener(_NoRedirect)
from .core import BROWSER_ORIGINS

class _OriginHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers()
        self.wfile.write(b"<html><body>caption-origin test origin</body></html>")
    def log_message(self,*a): pass

class ForwardProxy:
    def __init__(self, port=18080):
        self.port=port; self.seen=[]
        d=tempfile.mkdtemp(prefix="caption-origin-proxy-")
        cert=os.path.join(d,"cert.pem"); key=os.path.join(d,"key.pem")
        subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-keyout",key,
                        "-out",cert,"-days","2","-nodes","-subj","/CN=localhost"],
                       check=True,capture_output=True)
        self.ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); self.ctx.load_cert_chain(cert,key)
        self.sock=socket.socket(); self.sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.sock.bind(("127.0.0.1",port)); self.sock.listen(100)
        threading.Thread(target=self._serve,daemon=True).start()
    def close(self):
        try: self.sock.close()
        except OSError: pass
    def _serve(self):
        while True:
            try: c,_=self.sock.accept()
            except OSError: return
            threading.Thread(target=self._handle,args=(c,),daemon=True).start()
    def _handle(self,conn):
        try:
            data=b""
            while b"\r\n\r\n" not in data:
                chunk=conn.recv(4096)
                if not chunk: return
                data+=chunk
            method,target,_=data.split(b"\r\n")[0].decode().split(" ",2)
            if method!="CONNECT":
                # Plain-HTTP target: forward absolute-form request upstream.
                lines=data.split(b"\r\n\r\n")[0].decode("iso-8859-1").split("\r\n")
                headers={}
                for l in lines[1:]:
                    if ":" in l:
                        k,v=l.split(":",1); headers[k.strip()]=v.strip()
                r=urllib.request.Request(target,method=method,headers={
                    k:v for k,v in headers.items()
                    if k.lower() not in ("host","connection","proxy-connection","accept-encoding")})
                try:
                    resp=_OPENER.open(r,timeout=30); body=resp.read()
                    status=resp.status; hdrs=list(resp.headers.items())
                except urllib.error.HTTPError as e:
                    body=e.read(); status=e.code; hdrs=list(e.headers.items()) if e.headers else []
                self.seen.append({"url":target,"status":status,
                    "acao":dict((k.lower(),v) for k,v in hdrs).get("access-control-allow-origin"),
                    "origin":headers.get("Origin")})
                out=f"HTTP/1.1 {status} X\r\n".encode()
                for k,v in hdrs:
                    if k.lower() in ("content-length","transfer-encoding","content-encoding","connection"): continue
                    out+=f"{k}: {v}\r\n".encode()
                out+=f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()+body
                conn.sendall(out); conn.close(); return
            host=target.rsplit(":",1)[0]
            conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
            tls=self.ctx.wrap_socket(conn,server_side=True)
            req=b""
            while b"\r\n\r\n" not in req:
                chunk=tls.recv(4096)
                if not chunk: return
                req+=chunk
            lines=req.split(b"\r\n\r\n")[0].decode("iso-8859-1").split("\r\n")
            m,path,_=lines[0].split(" ",2)
            headers={}
            for l in lines[1:]:
                if ":" in l:
                    k,v=l.split(":",1); headers[k.strip()]=v.strip()
            url=f"https://{host}{path}"
            r=urllib.request.Request(url,method=m,headers={
                k:v for k,v in headers.items()
                if k.lower() not in ("host","connection","proxy-connection","accept-encoding")})
            try:
                resp=_OPENER.open(r,timeout=30); body=resp.read()
                status=resp.status; hdrs=list(resp.headers.items())
            except urllib.error.HTTPError as e:
                body=e.read(); status=e.code; hdrs=list(e.headers.items()) if e.headers else []
            self.seen.append({"url":url,"status":status,
                              "acao":dict((k.lower(),v) for k,v in hdrs).get("access-control-allow-origin"),
                              "origin":headers.get("Origin")})
            out=f"HTTP/1.1 {status} X\r\n".encode()
            for k,v in hdrs:
                if k.lower() in ("content-length","transfer-encoding","content-encoding","connection"): continue
                out+=f"{k}: {v}\r\n".encode()
            out+=f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()+body
            tls.sendall(out); tls.close()
        except Exception:
            try: conn.close()
            except Exception: pass

def browser_fetch(urls, timeout_ms=20000):
    """Return ({url:{origin:bool}}, chromium_version, proxy_seen).
    Requires playwright + chromium-headless-shell."""
    from playwright.sync_api import sync_playwright
    proxy=ForwardProxy()
    origins=[]
    for origin in BROWSER_ORIGINS:
        port=int(origin.rsplit(":",1)[1])
        s=http.server.HTTPServer(("127.0.0.1",port),_OriginHandler)
        threading.Thread(target=s.serve_forever,daemon=True).start(); origins.append(s)
    results={u:{} for u in urls}
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(proxy={"server":f"http://127.0.0.1:{proxy.port}","bypass":"127.0.0.1"})
            version=b.version
            for origin in BROWSER_ORIGINS:
                ctx=b.new_context(ignore_https_errors=True); pg=ctx.new_page()
                pg.goto(origin,timeout=timeout_ms)
                for url in urls:
                    before=len(proxy.seen)
                    try:
                        r=pg.evaluate("""async u=>{try{let r=await fetch(u);let t=await r.text();
                            return {ok:r.ok,status:r.status,webvtt:t.replace(/^\\ufeff/,'').startsWith('WEBVTT')}}
                            catch(e){return {ok:false,err:String(e)}}}""",url)
                    except Exception as e:
                        r={"ok":False,"err":str(e)[:200]}
                    seen_now=proxy.seen[before:]
                    if r.get("ok") and r.get("webvtt"):
                        results[url][origin]=True
                    elif seen_now and all(s["status"] is not None for s in seen_now):
                        # Upstream responded (incl. verbatim 3xx hops) and
                        # Chromium still refused: a CORS/mixed-content block,
                        # not a network failure.
                        results[url][origin]=False
                    else:
                        # No upstream response reached the proxy: network or
                        # proxy failure, indistinguishable from a block.
                        results[url][origin]=None
                ctx.close()
            b.close()
    finally:
        proxy.close()
        for s in origins: s.shutdown(); s.server_close()
    return results, version, proxy.seen
```

## results/manual_audit.json

```json
{
 "n": 40,
 "agree": 40,
 "seed": 9404,
 "annotator": "single (Muse), case-by-case reading of feed/episode/candidate/ACAO evidence",
 "cases": [
  {
   "audit_class": "strict",
   "name": "Think Fast Talk Smart: Communication Techniques",
   "feed_url": "https://feeds.transistor.fm/think-fast-talk-smart-communication-techniques",
   "episode": "352. Rethinks: A Record-Setting Coach\u2019s Guide to Communication",
   "pub_date": "Thu, 24 Dec 2026 06:00:00 -0800",
   "note": "Think Fast Talk Smart ep.352 (2026-12-24): single share.transistor.fm VTT, no alternative format, ACAO absent for both origins; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Closing Market Report",
   "feed_url": "https://feeds.transistor.fm/closing-market-report",
   "episode": "Fall 2026 Fertilizer Management Considerations",
   "pub_date": "Thu, 15 Oct 2026 07:00:00 -0500",
   "note": "Closing Market Report fertilizer episode (2026-10-15): Transistor VTT blocked, but JSON/SRT/HTML/plain alternatives declared; strict for WebVTT only, agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Carioca Connection - Brazilian Portuguese Conversation",
   "feed_url": "https://feeds.transistor.fm/carioca-connection-brazilian-portuguese-conversation-79ed6130-3df4-4e42-a017-6aadd7a6ff12",
   "episode": "Passeando com o Buddy {Having a Dog in the City}",
   "pub_date": "Thu, 24 Dec 2026 16:00:00 +0000",
   "note": "Carioca Connection pt-br episode (2026-12-24): Portuguese feed, Transistor transcription.vtt, ACAO absent; language matching correct, strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "The Circuit",
   "feed_url": "https://feeds.transistor.fm/the-circuit",
   "episode": "Episode 70!!! NPUs!!!!!!!!",
   "pub_date": "Sun, 02 Jun 2024 10:55:10 -0700",
   "note": "The Circuit ep.70 (2024-06-02): old episode is the most recent VTT-declaring item; Transistor blocked; strict agreed, recency subgroup excludes it.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Freak Show",
   "feed_url": "https://feeds.metaebene.me/freakshow/mp3",
   "episode": "FS316 Dauerfeuer",
   "pub_date": "Wed, 23 Dec 2026 04:49:01 +0000",
   "note": "Freak Show FS316 (2026-12-23, de-DE): freakshow.fm Podlove WebVTT over plain http, JSON alternative only, ACAO absent; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Practical AI",
   "feed_url": "https://feeds.transistor.fm/practical-ai-machine-learning-data-science-llm",
   "episode": "An AI Agent Walks Into a Bank\u2026",
   "pub_date": "Thu, 17 Dec 2026 05:00:00 -0500",
   "note": "Practical AI bank episode (2026-12-17): Transistor VTT blocked despite four alternative formats; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "This Week in Privacy",
   "feed_url": "https://feeds.transistor.fm/this-week-in-privacy",
   "episode": "They Hacked Their Own Customers to Fix a Breach?",
   "pub_date": "Sat, 12 Dec 2026 13:02:36 -0600",
   "note": "This Week in Privacy (2026-12-12): Transistor transcript.vtt with no alternatives, ACAO absent both origins; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Python Bytes",
   "feed_url": "https://pythonbytes.fm/episodes/rss",
   "episode": "#510 Glazing dux",
   "pub_date": "Tue, 22 Dec 2026 22:10:11 +0000",
   "note": "Python Bytes #510 (2026-12-22): self-hosted pythonbytes.fm VTT, no ACAO, no alternative; independent-config strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Acquired",
   "feed_url": "https://feeds.transistor.fm/acquired",
   "episode": "LEGO",
   "pub_date": "Sun, 06 Dec 2026 19:09:48 -0800",
   "note": "Acquired LEGO (2026-12-06): share.transistor.fm VTT blocked, plain-text alternative exists; matches ideation example, strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Retirement Answers",
   "feed_url": "https://feeds.transistor.fm/retirement-answers",
   "episode": "Working One More Year is Costing You More Than You Realize",
   "pub_date": "Tue, 08 Sep 2026 07:47:42 -0500",
   "note": "Retirement Answers (2026-09-08): Transistor VTT blocked, alternatives declared; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "How to Retire on Time",
   "feed_url": "https://feeds.transistor.fm/how-to-retire-on-time",
   "episode": "When You Love Working but Medicare Surcharges Keep Showing Up",
   "pub_date": "Thu, 24 Dec 2026 15:00:00 -0600",
   "note": "How to Retire on Time Medicare episode (2026-12-24): fresh Transistor VTT, ACAO absent; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Primary Technology",
   "feed_url": "https://feeds.transistor.fm/primary-technology",
   "episode": "iPhone 18 Pro Reviews, iOS 27 + Siri AI are OUT, AI Annihilation or Nah?",
   "pub_date": "Thu, 17 Sep 2026 13:31:24 -0400",
   "note": "Primary Technology iPhone episode (2026-09-17): Transistor blocked; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "Big Digital Energy",
   "feed_url": "https://feeds.transistor.fm/big-digital-energy",
   "episode": "Silicon Valley & Fracking, Wind is Dead? Bank's Carbon Footprint? | BDE 08.01.23",
   "pub_date": "Mon, 31 Jul 2023 22:05:02 -0700",
   "note": "Big Digital Energy (2023-07-31): oldest strict audit case, Transistor VTT still server-readable but CORS-blocked; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "The Bird Bath",
   "feed_url": "https://feeds.transistor.fm/the-bird-bath",
   "episode": "Patterson for $4.1B, TVC Merck\u2019d, VCA/Antech One Health",
   "pub_date": "Tue, 17 Dec 2024 09:00:00 -0500",
   "note": "The Bird Bath (2024-12-17): Transistor VTT blocked, alternatives present; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "strict",
   "name": "L.A. Marzulli Insights",
   "feed_url": "https://feeds.transistor.fm/la-marzulli-insights",
   "episode": "Our Blessed Hope: The Rapture of the Church!",
   "pub_date": "Tue, 03 Nov 2026 21:53:42 -0800",
   "note": "L.A. Marzulli Insights (2026-11-03): Transistor VTT blocked; strict agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "La Mano Peluda",
   "feed_url": "https://media.rss.com/la-mano-peluda/feed.xml",
   "episode": "La Mano Peluda I Martes 22 de Diciembre de 2026",
   "pub_date": "Wed, 23 Dec 2026 03:55:23 GMT",
   "note": "La Mano Peluda (2026-12-23, es): transcripts.rss.com ACAO * both origins; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "The Every Podcast",
   "feed_url": "https://rss2.flightcast.com/vh1lt5f2oeh4a5hn5jglgpzg.xml",
   "episode": "How Sahil Lavingia Built an IRS App With Claude",
   "pub_date": "Wed, 23 Dec 2026 14:00:00 -0000",
   "note": "The Every Podcast Sahil episode (2026-12-23): flightcast.com VTT ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Ron Ananian The Car Doctor",
   "feed_url": "https://www.omnycontent.com/d/playlist/e73c998e-6e60-432f-8610-ae210140c5b1/23b3ebcc-d509-4d04-8003-ae32006cd9bb/6079d671-6a0e-4c7c-bb47-ae32006cd9c9/podcast.rss",
   "episode": "Another VW, Another Repair, Another Sawzall Needed - Hour 1",
   "pub_date": "Sat, 19 Dec 2026 23:08:56 +0000",
   "note": "Ron Ananian Car Doctor (2026-12-19): api.omny.fm ACAO *, SRT/plain also declared; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "The Shit No One Tells You About Writing",
   "feed_url": "https://feeds.redcircle.com/92e239f2-2203-408a-956f-bca63701eced",
   "episode": "Insights from Jessica Brody on How to Write a Murder",
   "pub_date": "Thu, 24 Dec 2026 06:00:21 +0000",
   "note": "Shit No One Tells You About Writing (2026-12-24): S3 pod-public-transcripts bucket ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Watchdog on Wall Street with Chris Markowski",
   "feed_url": "https://www.spreaker.com/show/3513064/episodes/feed",
   "episode": "The Greatest Story Ever Told Isn\u2019t Over Yet",
   "pub_date": "Thu, 24 Dec 2026 21:00:02 +0000",
   "note": "Watchdog on Wall Street (2026-12-24): Spreaker transcription ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Science of Reading: The Podcast",
   "feed_url": "https://rss.buzzsprout.com/612361.rss",
   "episode": "A better way to teach our teachers, with Dr. Karen Betz",
   "pub_date": "Wed, 23 Apr 2025 02:00:00 -0400",
   "note": "Science of Reading (2025-04-23): Buzzsprout transcript.vtt ACAO *; resolved agreed despite older episode.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "The Modeling Insanity Podcast",
   "feed_url": "https://rss.buzzsprout.com/2199416.rss",
   "episode": "Episode 55: The Insanity Year End Christmas Spectacular",
   "pub_date": "Fri, 18 Dec 2026 15:00:00 -0500",
   "note": "Modeling Insanity Christmas episode (2026-12-18): Buzzsprout ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "The Sean Hannity Show",
   "feed_url": "https://www.omnycontent.com/d/playlist/e73c998e-6e60-432f-8610-ae210140c5b1/4a0aa31f-d7ec-4ee3-915f-ae300188d2da/554b2774-1072-4afc-88b3-ae300188d2e8/podcast.rss",
   "episode": "Best of Hannity: Peter Navarro on America's Manufacturing Comeback and the Fauci Controversy",
   "pub_date": "Thu, 24 Dec 2026 23:10:00 +0000",
   "note": "Sean Hannity best-of (2026-12-24): Omny ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Core Memory",
   "feed_url": "https://api.substack.com/feed/podcast/320996.rss",
   "episode": "Would You Upload Your Brain To Live Forever? - EP 102 Michael Andregg",
   "pub_date": "Wed, 23 Dec 2026 14:09:24 GMT",
   "note": "Core Memory brain-upload episode (2026-12-23): Substack transcript API ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "The BYC Podcast",
   "feed_url": "https://www.omnycontent.com/d/playlist/7784f840-c291-422a-924b-ad9000bbad71/f471b2a1-18b5-478a-bb27-adef016c50fe/117551c5-f081-4f2b-be60-adef016c5128/podcast.rss",
   "episode": "\"Where Have All The Hundreds Gone?\"",
   "pub_date": "Wed, 04 Dec 2024 03:34:19 +0000",
   "note": "BYC Podcast (2024-12-04): Omny ACAO * on older declared episode; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Falen, Colt & Jenny",
   "feed_url": "https://www.omnycontent.com/d/playlist/98a2599f-cd9b-4f2a-9be4-b22c00e585f2/2232c7bb-5ddd-4855-8241-b36701025e80/4ca42ca7-c49a-44a8-bae3-b36701025e89/podcast.rss",
   "episode": "6AM Hour - Colt's Gift That'll Keep Giving",
   "pub_date": "Wed, 23 Dec 2026 16:01:12 +0000",
   "note": "Falen Colt & Jenny 6AM hour (2026-12-23): Omny ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Lenny's Podcast: Product | Career | Growth",
   "feed_url": "https://api.substack.com/feed/podcast/10845.rss",
   "episode": "Why AI is creating a boom of new artists | Inside the next creator economy",
   "pub_date": "Tue, 22 Dec 2026 13:31:57 GMT",
   "note": "Lenny's Podcast AI artists episode (2026-12-22): Substack ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Stammplatz \u2013 Fu\u00dfball News t\u00e4glich",
   "feed_url": "https://stammplatz.podigee.io/feed/mp3",
   "episode": "Winter-Spezial #3: Weihnachtswunder",
   "pub_date": "Wed, 23 Dec 2026 23:01:00 +0000",
   "note": "Stammplatz Winter-Spezial (2026-12-23, de): Podigee CDN ACAO *, JSON alternative; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "Feeding The Mouth That Bites You: Parenting Teens Into Adulthood",
   "feed_url": "https://feeds.redcircle.com/ee1946d1-f358-4c27-a8c9-3d24cb517ac7",
   "episode": "Episode 282: Did Planned Emancipation Work? Let\u2019s Ask Dr. Ken\u2019s Son (Part 1)",
   "pub_date": "Tue, 22 Dec 2026 11:00:27 +0000",
   "note": "Feeding The Mouth That Bites You ep.282 (2026-12-22): S3 transcripts bucket ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "resolved",
   "name": "The UGC Industry Podcast",
   "feed_url": "https://rss.buzzsprout.com/2644189.rss",
   "episode": "Fired 5 Days Before His Wedding. 6 Months Later, $30K Months With UGC | Noah Montgomery, Episode 16",
   "pub_date": "Wed, 23 Dec 2026 14:00:00 -0600",
   "note": "UGC Industry Podcast (2026-12-23): Buzzsprout ACAO *; resolved agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Get Some with Gary Owen",
   "feed_url": "https://rss.art19.com/get-some-with-gary-owen",
   "episode": null,
   "pub_date": null,
   "note": "Get Some with Gary Owen: feed parsed, no same-language VTT declared on any item; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Luetin09 - Warhammer 40K Lore",
   "feed_url": "https://feeds.megaphone.fm/luetin09",
   "episode": null,
   "pub_date": null,
   "note": "Luetin09 Warhammer lore: no VTT declaration found; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Girls Gone Bible",
   "feed_url": "https://rss.libsyn.com/shows/556267/destinations/4804772.xml",
   "episode": null,
   "pub_date": null,
   "note": "Girls Gone Bible: no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "VREF | The Truth About the Aviation Market",
   "feed_url": "https://api.riverside.com/hosting/KlKGheoM.rss",
   "episode": null,
   "pub_date": null,
   "note": "VREF aviation episode feed: no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Chasin' The Racin'",
   "feed_url": "https://rss.libsyn.com/shows/156062/destinations/1016660.xml",
   "episode": null,
   "pub_date": null,
   "note": "Chasin' The Racin': no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "El Rinc\u00f3n De Los Errores",
   "feed_url": "https://feeds.acast.com/public/shows/6864161ed9fe1412183f8200",
   "episode": null,
   "pub_date": null,
   "note": "El Rincon De Los Errores (es): no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Comfort Eating with Siobh\u00e1n McSweeney",
   "feed_url": "https://feeds.acast.com/public/shows/c724f78c-8484-5e91-ab3f-7b530b4240dc",
   "episode": null,
   "pub_date": null,
   "note": "Comfort Eating Siobh\u00e1n McSweeney: no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Aftonbladet Krim",
   "feed_url": "https://podcast.stream.schibsted.media/ab/1285?podcast",
   "episode": null,
   "pub_date": null,
   "note": "Aftonbladet Krim (sv): Swedish feed, no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "Astrology of the Week Ahead with Chani Nicholas",
   "feed_url": "https://anchor.fm/s/8c3f52c8/podcast/rss",
   "episode": null,
   "pub_date": null,
   "note": "Astrology of the Week Ahead: no VTT declaration; no_vtt agreed.",
   "agree": true
  },
  {
   "audit_class": "no_vtt",
   "name": "VERY DELTA with Delta Work",
   "feed_url": "https://rss.art19.com/verydelta",
   "episode": null,
   "pub_date": null,
   "note": "VERY DELTA with Delta Work: no VTT declaration; no_vtt agreed.",
   "agree": true
  }
 ]
}```
