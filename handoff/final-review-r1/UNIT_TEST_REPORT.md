# UNIT_TEST_REPORT — P094 CaptionOrigin
```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
cachedir: .pytest_cache
rootdir: /home/hatch/workspace/p094-establishment
configfile: pyproject.toml
collecting ... collected 13 items

tests/test_cli.py::test_cli_no_vtt PASSED                                [  7%]
tests/test_cli.py::test_cli_feed_fail PASSED                             [ 15%]
tests/test_cli.py::test_cli_direct_vtt_blocked PASSED                    [ 23%]
tests/test_cli.py::test_cli_direct_vtt_resolved PASSED                   [ 30%]
tests/test_core.py::test_parse_and_candidates PASSED                     [ 38%]
tests/test_core.py::test_valid_vtt PASSED                                [ 46%]
tests/test_core.py::test_acao PASSED                                     [ 53%]
tests/test_core.py::test_classify_candidate_header PASSED                [ 61%]
tests/test_core.py::test_classify_candidate_browser PASSED               [ 69%]
tests/test_core.py::test_classify_episode_fallback PASSED                [ 76%]
tests/test_core.py::test_config_grouping PASSED                          [ 84%]
tests/test_core.py::test_wilson PASSED                                   [ 92%]
tests/test_core.py::test_config_of_s3_path_bucket PASSED                 [100%]

============================== 13 passed in 0.06s ==============================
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
    chk(f"\\cite{{{key}}}" in tex,f"uncited {key}")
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
                    resp=urllib.request.urlopen(r,timeout=30); body=resp.read()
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
                resp=urllib.request.urlopen(r,timeout=30); body=resp.read()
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
    with sync_playwright() as p:
        b=p.chromium.launch(proxy={"server":f"http://127.0.0.1:{proxy.port}","bypass":"127.0.0.1"})
        version=b.version
        for origin in BROWSER_ORIGINS:
            ctx=b.new_context(ignore_https_errors=True); pg=ctx.new_page()
            pg.goto(origin,timeout=timeout_ms)
            for url in urls:
                try:
                    r=pg.evaluate("""async u=>{try{let r=await fetch(u);let t=await r.text();
                        return {ok:r.ok,status:r.status,webvtt:t.replace(/^\\ufeff/,'').startsWith('WEBVTT')}}
                        catch(e){return {ok:false,err:String(e)}}}""",url)
                except Exception as e:
                    r={"ok":False,"err":str(e)[:200]}
                results[url][origin]=bool(r.get("ok") and r.get("webvtt"))
            ctx.close()
        b.close()
    return results, version, proxy.seen
```
