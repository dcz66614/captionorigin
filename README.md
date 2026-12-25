# CaptionOrigin (P094)

Audit whether a podcast episode's declared WebVTT captions can be read
by an anonymous third-party web player (CORS), verified in real
Chromium.

Headline (2026-12-25): **21/303 = 6.93%**
(Wilson 95% CI 4.58--10.36%) of eligible declared-WebVTT episodes in a
2,500-feed random sample (seed 9403) of 7,675 Apple
Podcasts chart feeds had no same-language WebVTT candidate readable
cross-origin. Excluding the largest strict hosting configuration
(transistor.fm): 1.40%.

## CLI
```bash
PYTHONPATH=src python3 -m caption_origin <RSS_URL>
PYTHONPATH=src python3 -m caption_origin --vtt <VTT_URL> [--browser] [--json]
```
Exit 1 = strict positive, 0 = resolved, 2 = error / no eligible
declared WebVTT / indeterminate. `--browser` needs playwright +
chromium-headless-shell and runs real Chromium fetch from two local
test origins through a header-preserving local forward proxy (see
SPEC_FREEZE.md for why, and the disclosure).

## Layout
- `paper/` paper (tex/pdf), `figures/`, `results/summary.json` (single
  source), `data/` frame/sample/scan records, `src/caption_origin/`
  core+fetch+browser+cli, `tests/`, `scripts/` reproduction pipeline.
- Reproduce: `scripts/build_frame.py`, `scripts/scan.py pilot|sample`,
  `scripts/check_candidates.py`, `scripts/browser_confirm.py`,
  `scripts/analyze.py`, `scripts/build_figures.py`,
  `scripts/build_docs.py`, `scripts/verify_all.py`.

MIT license. Anonymous GET only; no authentication or bypass.
