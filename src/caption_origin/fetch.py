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
