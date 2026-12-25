# P094 CaptionOrigin — SPEC_FREEZE (2026-12-25, before census)

## Question
Among chart-listed podcasts whose feed declares a WebVTT transcript, how
often can an anonymous third-party web player not read any same-language
declared WebVTT candidate cross-origin, although the file is valid and
server-readable?

## Frame
Apple Podcasts top-podcast charts frozen 2026-12-25: 20 country overall
charts (limit 200) + 32 US genre charts (limit 200), iTunes lookup
`feedUrl`, deduplicated by feed URL: 7,675 feeds (`data/frame.json`).
This is a chart-listed frame, not all podcasts. The PodcastIndex public
database snapshot (1.86 GB) was not used.

## Unit and headline
One episode per feed: the first (most recent) item declaring at least one
same-language `podcast:transcript type="text/vtt"` candidate. Same
language = language attribute absent (inherits feed language) or primary
subtag equals feed language primary subtag; if feed language unknown,
candidates matching the first candidate's language.
- Eligible: at least one candidate is server-readable (HTTP 200) and a
  valid WebVTT (WEBVTT header + at least one cue timing).
- Strict positive: eligible, and every eligible candidate is CORS-blocked:
  no matching `Access-Control-Allow-Origin` for either
  `https://example.com` or `https://example.org` server-side Origin
  checks, AND real Chromium `fetch` fails from both browser test origins
  (`http://127.0.0.1:18001`, `http://127.0.0.1:18002`) while a positive
  control (ACAO `*`) succeeds in the same browser session.
- Resolved: at least one eligible candidate is CORS-readable.
- Headline = strict positives / eligible episodes, Wilson 95% CI.
  Also report: feed-level declaration rate, hosting-configuration
  decomposition, leave-largest-configuration-out rate, configuration-equal
  mean, recency (episode <= 90 days) subgroup, Manski bounds over
  feed-unreadable/parse-error feeds for the declaration rate.

## Browser method (disclosed)
Chromium (Playwright headless shell) cannot tunnel through the VM egress
proxy, so it uses a local TLS-terminating forward proxy that fetches the
real upstream response preserving the browser Origin header and returns
status/headers/body verbatim; Chromium enforces CORS on that response.
Playwright route fulfilment was tested and rejected (bypasses CORS).
Server-side Origin checks corroborate ACAO values. Browser origins are
local HTTP origins, not public HTTPS origins; the server-side checks use
two public HTTPS origins. A candidate whose header check says readable
but browser fetch fails is `indeterminate`, never strict.

## Pilot (done before freeze of census)
Random 300 frame feeds, seed 9401: 256 no VTT declared, 32 declared,
6 feed unreadable, 6 parse error. Candidate checks: 31 eligible,
4 strict (header layer), 27 resolved, 1 invalid VTT. Strict hosting
configurations: transistor.fm (3), talkpython.fm (1) — only 2, so the
dot gate (>=3 independent configurations) is not yet met; census decides.
Dot examples independently reproduced 2026-12-25: Acquired
(share.transistor.fm) valid VTT, no ACAO, Chromium fetch blocked from
both origins; Darknet Diaries (f.prxu.org) ACAO `*`, fetch succeeds.

## Census GO gate (frozen)
GO to full delivery iff census yields: eligible >= 100, strict >= 10,
strict across >= 3 hosting configurations, all strict browser-confirmed,
and a random sample of >= 20 resolved browser-confirmed readable.
Otherwise NO-GO archive with the same evidence pack.

## Non-claims
Not a claim that captions are absent, that native apps cannot read them,
that a same-origin or allowlisted player cannot, or that any host
violates a specification. Plain-text/SRT/JSON alternatives are recorded
but do not resolve the WebVTT headline. No authentication, cookies, or
paywall bypass; anonymous GET only; concurrency <= 12; 429 = stop.

## Addendum 2026-12-25 (before sample results)
Full-frame census scan proved too slow through the egress proxy
(~700 feeds in 12 minutes; many multi-MB feeds). The census is replaced
by a simple random sample of 2,500 frame feeds, seed 9403, scanned with
the identical procedure; already-scanned sampled feeds are reused.
Headline and gates are unchanged, with Wilson CI now also covering
sampling. The partial alphabetical census rows are not used except
where they coincide with the random sample.
Feed fetch cap 4 MB / 18 s; oversized or truncated feeds fall back to
regex extraction of complete item blocks from the fetched prefix
(latest items first), flagged `parse_fallback` in the scan record.

## R2 addendum (2026-12-25, after Gemini R1 REVISE)
- Browser proxy no longer follows redirects: 3xx returned verbatim,
  Chromium applies CORS per hop; blocked only if upstream responded,
  else indeterminate. Strict 21 + resolved sample 40 re-run:
  strict 21/21 confirmed; resolved 39/40 (1 header/browser disagree:
  redirect hop without ACAO, final ACAO *).
- cachefly.net treated multi-tenant (backbeat.cachefly.net);
  pythonbytes.fm+talkpython.fm merged at operator level (4 operators).
- Audit classes corrected: 15 strict / 15 resolved / 10 no_vtt;
  no not-eligible episodes existed in sample.
- Headline definition and numbers unchanged: 21/303 = 6.93%.
