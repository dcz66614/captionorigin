# RESULTS_SUMMARY — P094 CaptionOrigin (2026-12-25)

Headline: **21/303 = 6.93%** (Wilson 95% CI
4.58--10.36%) of eligible declared-WebVTT episodes cannot be read by an
anonymous third-party web player (CORS), real-Chromium confirmed for
all 21 strict positives; 39/
40 sampled resolved confirmed readable.

- Frame: 7,675 Apple Podcasts chart feeds; random
  sample 2,500 (seed 9403). Pilot 300 (seed 9401): eligible
  31, strict (header) 4,
  configs {'talkpython.fm': 1, 'transistor.fm': 3}.
- Sample scan: {'no_vtt_declared': 2128, 'feed_parse_error': 11, 'declared_vtt': 303, 'feed_unreadable': 58}. Declaration rate 12.12%,
  Manski 12.12--14.88%.
- Checked declared 303: eligible 303,
  resolved 282, strict 21, not eligible
  0.
- Strict configurations: freakshow.fm (1), transistor.fm (17), pythonbytes.fm (1), backbeat.cachefly.net (1), talkpython.fm (1). Leave-largest-out
  (transistor.fm): 4/286 = 1.40%.
- Configuration-equal mean (eligible>=5, 9 configs):
  11.11%.
- Recent (<=90d): 12/240
  = 5.00%.
- Strict with alternative transcript format declared:
  15.
- Manual audit: 40/40 agreed (single annotator),
  classes {'strict': 15, 'resolved': 15, 'no_vtt': 10} (no not-eligible episodes existed).
- Strict operators (pythonbytes+talkpython merged): {'freakshow.fm': 1, 'transistor.fm': 17, 'talkpython.fm (incl. pythonbytes.fm)': 2, 'backbeat.cachefly.net': 1}.
- Parse-fallback (regex-prefix) scan rows: 322.

| Configuration | Eligible | Strict | Rate |
|---|---:|---:|---:|
| omny.fm | 85 | 0 | 0.00% |
| buzzsprout.com | 67 | 0 | 0.00% |
| spreaker.com | 51 | 0 | 0.00% |
| podigee-cdn.net | 18 | 0 | 0.00% |
| transistor.fm | 17 | 17 | 100.00% |
| pod-public-transcripts.s3.us-east-2.amazonaws.com | 15 | 0 | 0.00% |
| flightcast.com | 12 | 0 | 0.00% |
| substack.com | 10 | 0 | 0.00% |
| rss.com | 5 | 0 | 0.00% |
| podbean.com | 4 | 0 | 0.00% |
| libsyn.com | 4 | 0 | 0.00% |
| audiorella.com | 3 | 0 | 0.00% |
| blubrry.com | 3 | 0 | 0.00% |
| beehiiv.com | 2 | 0 | 0.00% |
| riverside.com | 1 | 0 | 0.00% |

Non-claims: not captions absent, not native-app failure, not a spec
violation. Browser method and limits: see SPEC_FREEZE.md / paper.
