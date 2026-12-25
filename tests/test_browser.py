import sys; sys.path.insert(0,"src")
from caption_origin.browser_check import _NoRedirect
def test_proxy_does_not_follow_redirects():
    h=_NoRedirect()
    assert h.redirect_request(None,None,301,"Moved",{},"https://x.example/") is None
