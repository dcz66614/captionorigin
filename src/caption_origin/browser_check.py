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
