# SEO/GEO Evidence Policy

Use this policy whenever a recommendation rests on a number, a benchmark, or a claim
about how a search or AI platform behaves.

## Purpose

Prevent overconfident guidance. SEO advice mixes three very different kinds of
knowledge -- what a standard or a platform's own documentation says, what field
studies keep finding, and what somebody is trying this quarter -- and a client cannot
tell them apart unless the report does.

## Confidence Tiers

### 1) Standards-based
Backed by a technical standard or by the platform's own documentation.

Examples:
- robots.txt group matching (RFC 9309)
- Canonical URLs, hreflang, robots meta directives (Google / Bing documentation)
- JSON-LD syntax; which structured data types Google shows as rich results
- Core Web Vitals thresholds: LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 at the 75th percentile

### 2) Widely observed
Reported repeatedly in field studies or large-sample analyses, not guaranteed by any
platform.

Examples:
- AI crawlers do not execute JavaScript
- Brand mentions correlate with visibility in AI answers
- Title and description length bands (a display heuristic: engines truncate by pixel width)

### 3) Experimental
Emerging, weakly validated, single-source, or contradicted by other evidence.

Examples:
- llms.txt as a visibility lever
- Any "ideal passage length" for AI extraction
- New robots.txt preference signals (`Content-Signal`, `Content-Usage`)

## Evidence Requirements

For each benchmark-style claim, include:

1. **Source label** (first-party docs, academic study, vendor study, internal data)
2. **Date context** (month and year)
3. **Scope** (sample size, platform, geography if known)
4. **Limitation note** (what it does not show)

`geo-optimization.md` keeps a numbered source table; cite it as `[S9]` rather than
restating the source in every sentence.

## Claim Formatting Standard

In reports:

`[Confidence: Widely observed] Claim text. Source: <name>, <month year>, scope: <summary>. Limitation: <summary>.`

## Rules

- Do not present an estimate as a guarantee, and never promise a ranking or a citation.
- No source available -> label the claim a **hypothesis** and drop the precise number.
- Sources conflict -> say so, and recommend a test.
- **Platform facts expire.** Every statement about what a search engine or AI
  assistant does carries the date it was checked. Older than six months: re-check it
  before it goes into a deliverable.
- **Correlation studies describe sites, not levers.** "Sites with X are cited more"
  is not "adding X gets you cited". Say which one the source shows.
- **A vendor's study of its own product category is a lead, not a fact.** Quote it
  with the vendor named.
- **Say how you read the source.** If the primary page could not be fetched and the
  claim comes from coverage of it, say so.
- **Measured beats recalled.** A value the probe or scanner measured on this site
  outranks any benchmark about sites in general.

## Experimental practices are never scored

`seo-scan.py` scores only checks that are Standards-based or Widely observed. A check
for an Experimental practice is **advisory**: it is reported, it carries weight 0,
and it can never lower a score or block a "10/10". Today that is `llms-txt`. Promote
a check out of advisory only when a platform documents the behaviour or independent
studies agree on the effect.

## Minimum Quality Bar (Audit Deliverables)

- No numeric uplift claim without evidence metadata.
- No platform-specific advice without a date.
- Every recommendation carries a confidence tier and a next verification step.
- Anything that was not fetched, read or measured is listed under **Could Not
  Verify** -- never folded into a finding.
