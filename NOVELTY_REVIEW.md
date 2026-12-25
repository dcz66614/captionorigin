# P094 CaptionOrigin — NOVELTY_REVIEW (2026-12-25)

## Claim boundary
CaptionOrigin measures one narrow thing: among chart-listed podcasts
declaring a same-language WebVTT transcript, the share whose declared
WebVTT cannot be read by an anonymous third-party web player because of
CORS, verified in a real Chromium fetch, decomposed by hosting
configuration. It does not claim captions are absent, that native apps
fail, or that any host violates a specification.

## Prior work read (live, 2026-12-25)
- Podcast Namespace transcript tag (official Podcasting 2.0 docs):
  per-episode typed transcript links (`text/vtt`, SRT, JSON, HTML,
  plain); official guidance notes browser implementations need open
  CORS headers on transcript files. So the requirement is documented;
  what is unmeasured is population compliance/readability.
  https://podcasting2.org/docs/podcast-namespace (read 2026-12-25)
- Podcast Standards Project (2025-03-24): PSP members 3.6x more likely
  to implement Podcasting 2.0 features; transcript adoption by hosting
  provider over 427,001 feeds. Measures tag adoption, not whether the
  linked WebVTT is cross-origin readable.
  https://podstandards.org/2025/03/24/podcast-standards-project-what-weve-achieved-and-what-comes-next/ (read 2026-12-25)
- "Do Podcasts Publish Transcripts?" (2026 data, feeds read 2026-12-07):
  77/383 (20.1%) declare a machine-readable transcript; by platform.
  Declaration only, no CORS/browser test.
  https://letsmakeapodcast.com/learn/do-podcasts-publish-transcripts (read 2026-12-25)
- Media Morpheus (September 2026): 52 purposive feeds, 10 declare
  transcripts; every tested transcript file returned successfully
  server-side. No cross-origin browser test.
  https://mediamorpheuspress.com/blog/do-podcast-transcripts-matter-more-than-the-audio (read 2026-12-25)
- W3C CORS Recommendation (2014) and WebVTT format: the mechanisms.
  https://www.w3.org/TR/2014/REC-cors-20140116/ ;
  https://www.w3.org/2013/07/webvtt.html (read 2026-12-25)
- Single-URL CORS testers exist (generic); they do not parse RSS,
  resolve same-language multi-candidate fallback, validate the VTT,
  or stratify by hosting configuration over a frozen frame.

## Gap
Targeted search on 2026-12-25 found adoption/declaration measurements
and server-side reachability checks, but no population measurement of
declared-WebVTT cross-origin browser readability with multi-candidate
fallback and hosting-configuration decomposition. This is a targeted
search result, not proof of absence; novelty is claimed only for that
measurement combination, and the CLI is the reusable artefact.

## Risks
- If strict positives collapse to one hosting configuration, the honest
  story is a single-configuration defect, reported as such with
  leave-largest-out rates (pre-registered in SPEC_FREEZE).
- Chart-listed frame is popularity-biased; no claim about all podcasts.
