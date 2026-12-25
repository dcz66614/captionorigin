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
