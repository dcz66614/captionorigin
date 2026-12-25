# P094 CaptionOrigin — Gemini final review R1

Independent thinking required; do not flatter. If this is packaging, FAIL it.
Verify every number/citation with live browsing where external; mark
unverified claims as unverified. Cover all 10 attachments individually.

## What it is
Podcast RSS declares per-episode WebVTT transcripts; anonymous
third-party web players can only read them cross-origin if the host
sends matching Access-Control-Allow-Origin. CaptionOrigin measures,
over a frozen Apple Podcasts chart frame (7,675 feeds) and a random
2,500-feed sample (seed 9403), how often the most recent
same-language declared WebVTT episode is valid and server-readable yet
CORS-blocked for both https://example.com and https://example.org and
in real Chromium fetch from two local test origins.

Headline: 21/303 = 6.93% (Wilson 95% CI 4.58-10.36%), strict across 5
hosting configurations (transistor.fm 17, freakshow.fm 1,
pythonbytes.fm 1, cachefly.net 1, talkpython.fm 1); excluding
transistor.fm 4/286 = 1.40%. All 21 strict browser-confirmed; 40/40
sampled resolved browser-confirmed. 13 tests pass; verify_all PASS;
manual audit 40/40 (single annotator).

## Known weak points to attack
- Browser origins are local HTTP, and Chromium reaches upstream via a
  local TLS-terminating forward proxy returning headers verbatim
  (VM egress blocks direct Chromium tunnels; route fulfilment was
  rejected because it bypasses CORS). Is the browser evidence sound?
- Census was replaced by a random sample mid-flight (disclosed in
  SPEC_FREEZE addendum before sample results).
- One episode per feed (most recent VTT-declaring), chart-listed frame.
- Transistor dominance: is the pooled headline honest given
  leave-largest-out 1.40%?

Attachments: paper.pdf, paper.tex, RESULTS_SUMMARY.md, summary.json,
SPEC_FREEZE.md, NOVELTY_REVIEW.md, UNIT_TEST_REPORT.md, analyze.py,
core.py, cli.py.

End with a literal line: FINAL_VERDICT: PASS or FINAL_VERDICT: REVISE
or FINAL_VERDICT: FAIL.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
