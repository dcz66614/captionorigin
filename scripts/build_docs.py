import json
s=json.load(open("results/summary.json"))
audit=json.load(open("results/manual_audit.json"))
def f2(x): return f"{x:.2f}"
hl=f2(s["headline_pct"]); lo,hi=[f2(x) for x in s["headline_wilson95_pct"]]
loo=s["leave_largest_strict_config_out"]
cfg_rows="\n".join(
    f'{c["config"]} & {c["eligible"]} & {c["strict"]} & {c["rate_pct"]:.2f}\\\\' 
    for c in s["configs"][:12])
cfg_md="\n".join(
    f'| {c["config"]} | {c["eligible"]} | {c["strict"]} | {c["rate_pct"]:.2f}% |'
    for c in s["configs"][:15])
strict_cfg=", ".join(f'{k} ({v})' for k,v in s["strict_configs"].items())
scan=s["sample_scan_counts"]
tex=r"""\documentclass[11pt]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{graphicx,booktabs,hyperref}
\title{CaptionOrigin: declared podcast WebVTT captions that anonymous
third-party web players cannot read}
\author{P094 CaptionOrigin}
\date{2026-12-25}
\begin{document}
\maketitle
\begin{abstract}
Podcast feeds can declare a WebVTT transcript per episode
\cite{namespace,psp}. A browser-based player on a third-party origin can
only read that file if the transcript host allows cross-origin access
\cite{cors,webvtt}. We sampled 2,500 chart-listed podcast feeds (seed
9403) from a frozen frame of @@FRAME@@ Apple Podcasts chart feeds. One
episode per feed (the most recent declaring a same-language
\texttt{text/vtt} transcript) was tested: server-side validity and
\texttt{Access-Control-Allow-Origin} for two public HTTPS origins, plus
real Chromium \texttt{fetch} confirmation for every strict positive and
a resolved sample. Of @@ELIG@@ eligible episodes (valid, server-readable
declared WebVTT), @@STRICT@@ (@@HL@@\%, Wilson 95\% CI @@LO@@--@@HI@@\%)
had no same-language WebVTT candidate readable cross-origin. Strict
positives span @@NCFG@@ hosting configurations (@@STRICTCFG@@),
i.e. @@NOP@@ operators after merging pythonbytes.fm and talkpython.fm
(same operator);
excluding the largest strict configuration (@@LOOCFG@@) the rate is
@@LOO@@\% (@@LOOK@@/@@LOON@@). This measures anonymous third-party
web-player access only: it does not claim captions are absent, that
native apps fail, or that any host violates a specification.
\end{abstract}

\section{Introduction}
The Podcast Namespace transcript tag lets a feed point each episode at a
typed transcript file \cite{namespace}. Adoption studies measure whether
the tag is declared \cite{psp,declared2026,morpheus}. A web player,
however, runs on some other origin: reading the declared WebVTT with
\texttt{fetch} or a \texttt{<track>} element requires the transcript
host to return a matching \texttt{Access-Control-Allow-Origin} header
\cite{cors}. If it does not, the declared captions silently fail to
appear in that player even though the file exists and downloads fine
server-side. CaptionOrigin measures how often that happens, with
multi-candidate same-language fallback, real-browser confirmation, and
hosting-configuration decomposition. The accompanying CLI
(\texttt{caption-origin}) audits a feed or a direct WebVTT URL and
exits 1 iff the episode is a strict positive.

\section{Method}
\textbf{Frame and sample.} Apple Podcasts top-podcast charts frozen
2026-12-25 (20 country overall charts and 32 US genre charts, limit 200
each), iTunes lookup \texttt{feedUrl}, deduplicated to @@FRAME@@ feeds.
Simple random sample of 2,500 feeds, seed 9403. A full-frame census was
attempted first and replaced by this sample before sample results were
seen (scan throughput through the egress proxy); the partial
alphabetical census rows are used only where they coincide with the
sample. Pilot: random 300 feeds, seed 9401.

\textbf{Unit.} One episode per feed: the first item declaring at least
one same-language \texttt{text/vtt} candidate (language absent, or
primary subtag equal to the feed language). Eligible episodes have at
least one candidate that is HTTP 200 and a valid WebVTT (header plus a
cue timing). Strict positives are eligible episodes where every
eligible candidate lacks a matching ACAO for both
\texttt{https://example.com} and \texttt{https://example.org} and real
Chromium fetch fails from both browser test origins. Any readable
candidate resolves the episode; plain-text/SRT/JSON alternatives are
recorded but do not resolve the WebVTT headline.

\textbf{Browser confirmation.} Chromium (Playwright headless shell,
version recorded in \texttt{summary.json}) cannot tunnel through the VM
egress proxy, so it uses a local TLS-terminating forward proxy that
fetches the real upstream response preserving the browser
\texttt{Origin} header and returns status, headers and body verbatim,
including 3xx redirects (the proxy does not follow them), so Chromium
itself follows each hop and applies CORS at every hop; a fetch counts
as blocked only when an upstream response reached the proxy, otherwise
it is indeterminate. Chromium enforces CORS on that response. One
sampled resolved episode was header/browser-disagreeing for exactly
this reason (redirect hop without ACAO, final response ACAO
\texttt{*}), and one strict candidate is plain HTTP, which an HTTPS
player would additionally block as mixed content. Playwright route fulfilment
was tested and rejected because it bypasses CORS. Browser origins are
two local HTTP origins; server-side checks use two public HTTPS
origins. Header/browser disagreement is indeterminate, never strict.
Positive control (ACAO \texttt{*}) and negative control (no ACAO) were
verified in the same setup before the census: Darknet Diaries
(\texttt{f.prxu.org}, ACAO \texttt{*}) fetched successfully from both
origins; Acquired (\texttt{share.transistor.fm}, no ACAO) was blocked
from both, reproducing the ideation examples independently.

\textbf{Audit.} @@AUDITN@@ cases (@@AUDITCLASSES@@; the sample contained
no not-eligible episodes, so that class could not be audited) were read
case by case (single annotator); @@AUDITAGREE@@ agreed with the
classifier. Per-case notes are reproduced
in the unit-test report.

\section{Results}
Sample scan of 2,500 feeds: @@DECLARED@@ declared a same-language
WebVTT on some episode (@@DECLRATE@@\%), @@NOVTT@@ declared none,
@@UNREAD@@ were feed-unreadable and @@PARSEERR@@ parse errors
(declaration Manski bounds @@MLO@@--@@MHI@@\%). Of the declared
episodes checked, @@ELIG@@ were eligible, @@NOTELIG@@ not eligible
(invalid or server-unreadable WebVTT), and @@STRICT@@ were strict
positives: headline @@HL@@\% (@@STRICT@@/@@ELIG@@, Wilson 95\% CI
@@LO@@--@@HI@@\%). All @@STRICT@@ strict positives were confirmed by
real Chromium fetch failure from both origins; @@RESCONF@@ of
@@RESSAMP@@ sampled resolved episodes were confirmed readable.

\begin{figure}[htbp]\centering
\includegraphics[width=0.78\textwidth]{../figures/fig1_funnel.pdf}
\caption{Funnel from frame to strict positives.}
\end{figure}

\begin{table}[htbp]\centering
\begin{tabular}{lrrr}\toprule
Hosting configuration & Eligible & Strict & Rate (\%)\\\midrule
@@CFGROWS@@
\bottomrule\end{tabular}
\caption{Eligible episodes and strict positives by hosting
configuration (top 12 by eligible).}
\end{table}

\begin{figure}[htbp]\centering
\includegraphics[width=0.82\textwidth]{../figures/fig2_configs.pdf}
\caption{Strict rate by hosting configuration (eligible $\geq$ 5).}
\end{figure}

\clearpage
\textbf{Decomposition.} Strict configurations: @@STRICTCFG@@.
pythonbytes.fm and talkpython.fm are one operator, so the strict set
spans @@NOP@@ operators (@@STRICTOPS@@); backbeat.cachefly.net is a
tenant subdomain of the multi-tenant cachefly.net CDN, not the CDN
itself.
Excluding the largest strict configuration (@@LOOCFG@@), the rate is
@@LOO@@\% (@@LOOK@@/@@LOON@@). The configuration-equal mean over
configurations with at least 5 eligible episodes
(@@CFGN@@ configurations) is @@CFGMEAN@@\%. Among episodes published
within 90 days, @@RECSTRICT@@/@@RECELIG@@ (@@RECRATE@@\%) were strict.
@@ALT@@ strict episodes also declared a non-WebVTT transcript format,
which does not resolve the WebVTT headline but means a text alternative
exists for those episodes.

\section{Discussion}
The defect is a hosting-configuration property, not a per-show choice:
shows on a configuration without ACAO inherit the block, and shows on
configurations serving ACAO \texttt{*} are readable. That is why the
configuration decomposition and leave-largest-out rate matter more than
the pooled headline. The fix on the host side is one response header;
the workaround on the player side (server-side proxying) is exactly the
infrastructure small web players were trying to avoid. Prior adoption
work \cite{psp,declared2026,morpheus} counts declarations; a declared
transcript that a class of clients cannot read is a different, narrower
failure, and it is the one measured here.

\section{Limitations}
Chart-listed frame (popularity-biased), one episode per feed, anonymous
access only (allowlisted origins and authenticated players are out of
scope), local browser test origins with a header-preserving forward
proxy (disclosed in Method), feed fetch cap 4\,MB with regex-prefix
fallback for oversized feeds, single-annotator audit, targeted novelty
search. Episode recency uses the declared episode's publication date;
older declared episodes remain in the headline because players surface
back catalogues, with the 90-day subgroup reported separately.

\section{Conclusion}
@@HL@@\% of eligible declared-WebVTT episodes in this chart-listed
sample cannot be read by an anonymous third-party web player, spanning
@@NCFG@@ hosting configurations (@@NOP@@ operators); excluding the
largest, @@LOO@@\%
remain. Declaring captions is not the same as making them readable.

\begin{thebibliography}{9}
\bibitem{namespace} Podcasting 2.0 Podcast Namespace documentation
(transcript tag; official guidance notes browser implementations need
open CORS headers on transcript files), read 2026-12-25.
\url{https://podcasting2.org/docs/podcast-namespace}
\bibitem{psp} Podcast Standards Project, ``What We've Achieved, and
What Comes Next'', 2025-03-24, read 2026-12-25.
\url{https://podstandards.org/2025/03/24/podcast-standards-project-what-weve-achieved-and-what-comes-next/}
\bibitem{declared2026} ``Do Podcasts Publish Transcripts?'' 2026 data,
feeds read 2026-12-07, read 2026-12-25.
\url{https://letsmakeapodcast.com/learn/do-podcasts-publish-transcripts}
\bibitem{morpheus} Media Morpheus, ``Why Podcast Transcripts May Matter
More to AI Than the Audio'', September 2026, read 2026-12-25.
\url{https://mediamorpheuspress.com/blog/do-podcast-transcripts-matter-more-than-the-audio}
\bibitem{cors} W3C, Cross-Origin Resource Sharing, Recommendation
2014-01-16, read 2026-12-25.
\url{https://www.w3.org/TR/2014/REC-cors-20140116/}
\bibitem{webvtt} W3C, WebVTT: The Web Video Text Tracks Format, read
2026-12-25. \url{https://www.w3.org/2013/07/webvtt.html}
\end{thebibliography}
\end{document}
"""
repl={
"@@FRAME@@":f'{s["frame"]["feeds"]:,}',"@@ELIG@@":str(s["eligible"]),
"@@STRICT@@":str(s["strict"]),"@@HL@@":hl,"@@LO@@":lo,"@@HI@@":hi,
"@@NCFG@@":str(len(s["strict_configs"])),"@@STRICTCFG@@":strict_cfg,
"@@LOOCFG@@":str(loo["config"]),"@@LOO@@":f2(loo["rate_pct"]),
"@@LOOK@@":str(loo["strict"]),"@@LOON@@":str(loo["eligible"]),
"@@AUDITN@@":str(audit["n"]),"@@AUDITAGREE@@":str(audit["agree"]),
"@@AUDITCLASSES@@":", ".join(f"{v} {k.replace(chr(95),chr(92)+chr(95))}" for k,v in s["audit"]["classes"].items()),
"@@NOP@@":str(len(s["strict_operators"])),
"@@STRICTOPS@@":", ".join(f"{k} ({v})" for k,v in s["strict_operators"].items()),
"@@DECLARED@@":str(scan.get("declared_vtt",0)),
"@@DECLRATE@@":f2(s["declaration_rate_pct"]),
"@@NOVTT@@":str(scan.get("no_vtt_declared",0)),
"@@UNREAD@@":str(scan.get("feed_unreadable",0)),
"@@PARSEERR@@":str(scan.get("feed_parse_error",0)),
"@@MLO@@":f2(s["declaration_manski_pct"][0]),"@@MHI@@":f2(s["declaration_manski_pct"][1]),
"@@NOTELIG@@":str(s["not_eligible"]),
"@@RESCONF@@":str(s["browser"]["resolved_confirmed"]),
"@@RESSAMP@@":str(s["browser"]["resolved_sample"]),
"@@CFGROWS@@":cfg_rows,"@@CFGN@@":str(s["config_equal_n_ge5"]),
"@@CFGMEAN@@":f2(s["config_equal_mean_pct_ge5"]),
"@@RECSTRICT@@":str(s["recent_90d"]["strict"]),
"@@RECELIG@@":str(s["recent_90d"]["eligible"]),
"@@RECRATE@@":f2(s["recent_90d"]["rate_pct"] or 0),
"@@ALT@@":str(s["strict_with_alternative_format"]),
}
for k,v in repl.items(): tex=tex.replace(k,v)
assert "@@" not in tex, [l for l in tex.splitlines() if "@@" in l]
open("paper/paper.tex","w").write(tex)

results=f"""# RESULTS_SUMMARY — P094 CaptionOrigin (2026-12-25)

Headline: **{s['strict']}/{s['eligible']} = {hl}%** (Wilson 95% CI
{lo}--{hi}%) of eligible declared-WebVTT episodes cannot be read by an
anonymous third-party web player (CORS), real-Chromium confirmed for
all {s['strict']} strict positives; {s['browser']['resolved_confirmed']}/
{s['browser']['resolved_sample']} sampled resolved confirmed readable.

- Frame: {s['frame']['feeds']:,} Apple Podcasts chart feeds; random
  sample 2,500 (seed 9403). Pilot 300 (seed 9401): eligible
  {s['pilot']['eligible']}, strict (header) {s['pilot']['strict_header']},
  configs {s['pilot']['strict_configs']}.
- Sample scan: {scan}. Declaration rate {f2(s['declaration_rate_pct'])}%,
  Manski {f2(s['declaration_manski_pct'][0])}--{f2(s['declaration_manski_pct'][1])}%.
- Checked declared {s['checked_declared']}: eligible {s['eligible']},
  resolved {s['resolved']}, strict {s['strict']}, not eligible
  {s['not_eligible']}.
- Strict configurations: {strict_cfg}. Leave-largest-out
  ({loo['config']}): {loo['strict']}/{loo['eligible']} = {f2(loo['rate_pct'])}%.
- Configuration-equal mean (eligible>=5, {s['config_equal_n_ge5']} configs):
  {f2(s['config_equal_mean_pct_ge5'])}%.
- Recent (<=90d): {s['recent_90d']['strict']}/{s['recent_90d']['eligible']}
  = {f2(s['recent_90d']['rate_pct'] or 0)}%.
- Strict with alternative transcript format declared:
  {s['strict_with_alternative_format']}.
- Manual audit: {audit['agree']}/{audit['n']} agreed (single annotator),
  classes {s['audit']['classes']} (no not-eligible episodes existed).
- Strict operators (pythonbytes+talkpython merged): {s['strict_operators']}.
- Parse-fallback (regex-prefix) scan rows: {s['parse_fallback_rows']}.

| Configuration | Eligible | Strict | Rate |
|---|---:|---:|---:|
{cfg_md}

Non-claims: not captions absent, not native-app failure, not a spec
violation. Browser method and limits: see SPEC_FREEZE.md / paper.
"""
open("RESULTS_SUMMARY.md","w").write(results)
readme=f"""# CaptionOrigin (P094)

Audit whether a podcast episode's declared WebVTT captions can be read
by an anonymous third-party web player (CORS), verified in real
Chromium.

Headline (2026-12-25): **{s['strict']}/{s['eligible']} = {hl}%**
(Wilson 95% CI {lo}--{hi}%) of eligible declared-WebVTT episodes in a
2,500-feed random sample (seed 9403) of {s['frame']['feeds']:,} Apple
Podcasts chart feeds had no same-language WebVTT candidate readable
cross-origin. Excluding the largest strict hosting configuration
({loo['config']}): {f2(loo['rate_pct'])}%.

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
"""
open("README.md","w").write(readme)
print("docs written",hl)
