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
