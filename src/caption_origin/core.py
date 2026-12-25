"""Pure classification logic for CaptionOrigin.

A strict positive is an episode whose declared same-language WebVTT
candidate(s) are valid and server-readable, yet no candidate is readable
cross-origin: every candidate lacks a matching Access-Control-Allow-Origin
for both test origins and (when run) real Chromium fetch fails from both
browser origins.  This measures anonymous third-party web-player access
only; it does not claim captions are absent or unreachable by other means.
"""
import math, re
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

PODCAST_NS = "https://podcastindex.org/namespace/1.0"
TEST_ORIGINS = ("https://example.com", "https://example.org")
BROWSER_ORIGINS = ("http://127.0.0.1:18001", "http://127.0.0.1:18002")

def host_of(url):
    try: return (urlparse(url).hostname or "").lower()
    except Exception: return ""

def registrableish(host):
    """Hosting-configuration key: last two labels, with known multi-tenant
    suffixes kept at three labels so distinct tenants are not merged."""
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 4 and parts[-2:] == ["amazonaws","com"] and parts[-3].startswith("s3"):
        return ".".join(parts[-4:])
    if len(parts) <= 2: return host
    multi = {"s3.amazonaws.com","github.io","gitlab.io","amazonaws.com","cloudfront.net","azureedge.net","blob.core.windows.net","storage.googleapis.com","firebaseapp.com","web.app","herokuapp.com","netlify.app","vercel.app","pages.dev","workers.dev","r2.dev","digitaloceanspaces.com","linodeobjects.com","wasabisys.com","backblazeb2.com","supabase.co","cachefly.net"}
    for suf in multi:
        if host == suf or host.endswith("." + suf):
            keep = len(suf.split(".")) + 1
            return ".".join(parts[-keep:])
    return ".".join(parts[-2:])

def is_valid_vtt(data: bytes) -> bool:
    if not data: return False
    text = data[:200000].decode("utf-8", "ignore").lstrip("\ufeff")
    if not text.startswith("WEBVTT"): return False
    # at least one cue timing line with WebVTT timestamps
    return re.search(r"(?:\d{2}:)?\d{2}:\d{2}\.\d{3}\s+-->\s+"
                     r"(?:\d{2}:)?\d{2}:\d{2}\.\d{3}", text) is not None

def acao_allows(acao, origin):
    # Fetch/CORS: ACAO is a single value ("*" or one serialized origin);
    # a comma-joined multi-value header is rejected by browsers.
    if acao is None: return False
    v = str(acao).strip()
    if "," in v: return False
    return v == "*" or v == origin

def classify_candidate(server_ok, valid_vtt, acao_by_origin, browser_by_origin=None):
    """browser_by_origin: dict origin->bool ok, or None if not run."""
    if not server_ok: return "server_unreadable"
    if not valid_vtt: return "invalid_vtt"
    header_ok = [acao_allows(acao_by_origin.get(o), o) for o in TEST_ORIGINS]
    if browser_by_origin is None:
        return "cors_readable_header" if any(header_ok) else "cors_blocked_header"
    browser_vals = [browser_by_origin.get(o) for o in BROWSER_ORIGINS]
    if any(v is True for v in browser_vals): return "cors_readable_browser"
    if any(v is None for v in browser_vals): return "indeterminate_browser"
    if any(header_ok): return "header_browser_disagree"
    return "cors_blocked_browser"

def classify_episode(candidate_classes):
    """candidate_classes for same-language valid-server candidates only
    are passed separately by caller; here all candidate classes."""
    eligible = [c for c in candidate_classes if c in
                ("cors_readable_header","cors_blocked_header","cors_readable_browser",
                 "cors_blocked_browser","header_browser_disagree","indeterminate_browser")]
    if not eligible: return "not_eligible"
    if any(c in ("cors_readable_header","cors_readable_browser") for c in eligible):
        return "resolved"
    if any(c in ("header_browser_disagree","indeterminate_browser") for c in eligible):
        return "indeterminate"
    return "strict_positive"

def _local(tag): return tag.rsplit("}",1)[-1]

def parse_feed(xml_bytes):
    """Return (channel_title, language, episodes). Each episode:
    title, pub_date_raw, guid, transcripts[{url,type,language,rel}]."""
    root = ET.fromstring(xml_bytes)
    channel = None
    for el in root.iter():
        if _local(el.tag) == "channel": channel = el; break
    if channel is None: raise ValueError("no channel")
    title = ""; language = ""
    episodes = []
    for child in channel:
        name = _local(child.tag)
        if name == "title" and not title: title = (child.text or "").strip()
        elif name == "language" and not language: language = (child.text or "").strip()
        elif name == "item":
            ep = {"title":"", "pub_date":"", "guid":"", "transcripts":[]}
            for f in child:
                fn = _local(f.tag)
                if fn == "title" and not ep["title"]: ep["title"] = (f.text or "").strip()
                elif fn == "pubDate": ep["pub_date"] = (f.text or "").strip()
                elif fn == "guid": ep["guid"] = (f.text or "").strip()
                elif fn == "transcript":
                    ep["transcripts"].append({
                        "url": f.get("url","").strip(),
                        "type": (f.get("type","") or "").strip().lower(),
                        "language": (f.get("language","") or "").strip(),
                        "rel": (f.get("rel","") or "").strip(),
                    })
            episodes.append(ep)
    return title, language, episodes

def vtt_candidates(episode, feed_language=""):
    """Same-language WebVTT candidates: type text/vtt; language absent
    (inherits feed) or matching feed primary subtag; if feed language
    unknown, keep all and group by declared language of first."""
    cands = [t for t in episode["transcripts"]
             if t["type"].split(";")[0].strip() == "text/vtt" and t["url"]]
    if not cands: return []
    feed_primary = (feed_language or "").lower().split("-")[0]
    if feed_primary:
        same = [t for t in cands if not t["language"] or
                t["language"].lower().split("-")[0] == feed_primary]
        return same
    first_lang = (cands[0]["language"] or "").lower().split("-")[0]
    return [t for t in cands if (t["language"] or "").lower().split("-")[0] == first_lang]

def wilson(k, n, z=1.959963984540054):
    if n == 0: return (0.0, 0.0)
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return (max(0.0,c-h), min(1.0,c+h))

def config_of(url):
    host=host_of(url)
    parts=host.split(".")
    if len(parts)>=3 and parts[-2:]==["amazonaws","com"] and parts[0].startswith("s3"):
        seg=[x for x in urlparse(url).path.split("/") if x]
        if seg: return seg[0]+"."+host
    return registrableish(host)
