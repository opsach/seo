# Owned-Data Ingestion Guide

How the audit pipeline consumes data the client already owns — Search Console,
crawler exports, CrUX/PageSpeed, analytics, backlink and local-SEO tools — and data
the orchestrator can pull through connectors. Owned data upgrades findings from
*inferred from code* to *data-backed*, and it is always optional: **no department
ever blocks on missing data.** If a file isn't there, proceed without it and record
the gap.

---

## 1. The `seo-data/` Convention

Look for a `seo-data/` directory in the audited project root (or a path the user
names). Match files by content and header row, not just filename — exports get
renamed. Typical drops:

| Data source | Typical files | Telltale headers/content |
|---|---|---|
| GSC Performance export | `gsc-performance*.csv`, `Queries.csv`, `Pages.csv` | `Query`/`Top queries`, `Clicks`, `Impressions`, `CTR`, `Position` |
| GSC Search generative AI report | `gsc-genai*.csv`, `AI*.csv` | `Page`, `Impressions`, no `Clicks` column; dates on or after 2026-05-18 |
| GSC Indexing / Pages export | `Coverage.csv`, `gsc-pages*.csv` | `URL`, `Coverage`/`State`/`Reason`, `Last crawled` |
| Bing Webmaster Tools — AI Performance | `bing-ai*.csv`, `ai-performance*.csv` | `Citations`, `Grounding queries`, `Cited pages` |
| Crawler export (Screaming Frog, Sitebulb) | `internal_all.csv`, `internal_html.csv`, `page_titles*.csv`, `response_codes*.csv`, `canonicals*.csv`, `redirect*chains*.csv`, `hreflang*.csv` | `Address`, `Status Code`, `Indexability`, `Title 1`, `Canonical Link Element 1` |
| PageSpeed / CrUX | `psi*.json`, `crux*.csv/json`, Lighthouse JSON | `lighthouseResult`, `loadingExperience`, LCP/CLS/INP fields |
| Analytics export | `ga4*.csv`, `analytics*.csv`, `referrals*.csv` | `Session source`/`Source / medium`, `Sessions`, `Landing page`, `Key events` |
| Server / CDN logs | `access*.log*`, `logs*.csv` | request lines with user agents; look for `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Googlebot`, `bingbot` |
| Backlink tools | `ahrefs*.csv`, `semrush*.csv`, `majestic*.csv`, `backlinks*.csv`, `referring*domains*.csv` | `Referring page`, `Domain rating`/`Authority Score`, `Anchor`, `Target URL`, `Lost` |
| Local SEO tools / Business Profile | `gbp*.csv`, `local-rank*.csv`, `citations*.csv`, `reviews*.csv` | `Calls`, `Direction requests`, grid coordinates, `NAP`, `Rating` |
| AI-visibility tools | `ai-visibility*.csv`, `llm-mentions*.csv`, `prompts*.csv` | `Prompt`, `Model`/`Engine`, `Mentioned`, `Cited URL` |
| Merchant Center | `merchant*.csv`, `products*.tsv` | `id`, `price`, `availability`, `Disapproved` |
| Anything else | keyword lists, support-ticket exports, internal search logs | judge by content |

Rules for reading:
- **Record provenance on first read:** filename, export date range (from the file or
  its metadata), row count. Every claim derived from the file cites
  `filename (date range)`.
- **Data is a snapshot.** A 6-month-old crawl describes the old site. If file dates
  and current code disagree, the code/live site wins — flag the discrepancy, don't
  average it.
- **Never fabricate rows.** If a needed column is absent, the analysis that needs it
  is simply not available.
- Large files: sample intelligently (top N by clicks/impressions, all non-200 rows,
  all duplicates) rather than reading every row. Logs: aggregate with a shell
  one-liner, never page through them.

### Known breaks in the data

Say so in the report whenever a comparison crosses one of these:

- **Search Console impressions, September 2025.** Google stopped honouring the
  `num=100` results parameter around 10-12 Sept 2025; rank-tracker traffic that had
  inflated desktop impressions disappeared. A drop in impressions with a *better*
  average position across that date is a reporting artefact, not a visibility change
  [Widely observed — trade analyses of several hundred properties].
- **Search Console generative-AI report** has no data before 18 May 2026 and no
  clicks. Absence before that date means "not reported", not "not shown".
- **Bing AI Performance** started as a preview in February 2026 and reports
  citations, not clicks.
- **Third-party metrics** (keyword volume, difficulty, domain authority, traffic
  estimates, "AI visibility score") are each vendor's model. Quote them with the
  vendor named and never as measurements.

## 2. Who Uses What

Departments read only the slices below — no department re-analyzes another's slice.

| Department | Files | What to extract |
|---|---|---|
| **Discovery** | all | Inventory only: what exists, dates, row counts → Data Inventory table in the brief. No analysis. |
| **Technical SEO** | Crawler response codes / canonicals / redirect chains / indexability / hreflang; GSC Indexing; server logs | Non-200 URLs at scale, canonical mismatches, redirect chains, noindexed-but-linked pages, sitemap vs crawl orphans, GSC exclusion reasons, crawl spent on junk URLs |
| **On-Page** | Crawler titles / descriptions / H1 exports; GSC Performance | Duplicate or missing titles and descriptions at scale; **title-rewrite candidates:** queries at position ≤ 10 whose CTR is clearly below their neighbours' |
| **Structured Data** | Crawler structured-data reports; Merchant Center | Validation errors at scale, per-template coverage, product-data mismatches |
| **Performance** | PSI/Lighthouse/CrUX exports; crawler response times | Field CWV per template (this replaces "needs field data"), slowest URL clusters |
| **GEO/AEO** | GSC generative-AI report; Bing AI Performance; analytics referrals; server logs; AI-visibility exports | Which pages are shown or cited in AI answers; AI-assistant referral sessions; which AI crawlers fetch the site and what status they get; prompt-level mentions |
| **Authority & Off-Site** | Backlink exports (client and competitors); GSC Links; review exports; brand-monitoring exports | Referring-domain trend, anchors, lost and broken links, competitor link gap, review volume and recency |
| **Local SEO** | Business Profile performance; local rank grids; citation audits; review exports | Calls / directions / clicks, where in the service area the listing appears, NAP inconsistencies and duplicates |
| **Content Strategy** | GSC Performance; internal search logs; support/sales exports; keyword lists and volume exports | Striking-distance queries (position 5–20 with impressions), themes with no matching page, cannibalization (two URLs trading rank for one query) |
| **Competitive Intel** | Backlink / visibility exports that include competitors | Client-vs-competitor gaps only from real rows — never estimate a competitor's traffic |
| **Roadmap Director** | none directly | Reads departments' evidence classes; reports the Data Coverage line and what missing data would change |

## 3. Evidence Classes

Every finding in a Department Report carries one evidence class:

- **data-backed** — derived from an owned-data file (cite file + date range), a
  connector pull saved to `seo-data/`, or a direct measurement by the probe or
  scanner.
- **inferred** — derived from reading code, templates or search results; the pattern
  reliably produces the issue but nothing measures its scale.
- **needs-data** — a real question the audit cannot answer without a named export;
  list it in the report's data-request section with *exactly* what to export and
  what it would change.

Confidence tiers (evidence-policy.md) still apply on top: evidence class says *how we
know it's happening here*; confidence tier says *how established the recommendation
practice is*. A finding can be data-backed + Experimental, or inferred +
Standards-based.

## 4. Graceful Degradation (non-negotiable)

1. No data folder, no exports → run the full audit from code/live fetches exactly as
   before. This is normal, not an error.
2. Ask for data **once** at intake (pipeline Stage 1). Never re-ask mid-pipeline;
   never pause a department to wait for a file.
3. Corrupt/unreadable/ambiguous file → skip it, record it under Could Not Verify with
   the reason, continue.
4. Each department's report lists its top 1–3 **needs-data** requests. The director
   consolidates these into one client-facing data request for the next cycle —
   deduplicated, each with the expected payoff.
5. The Data Coverage line in the executive summary states plainly: which sources were
   provided, which findings are data-backed vs inferred, and the single most valuable
   missing export.

## 5. Data From Connectors

A session may have data connectors (MCP servers) for Search Console, analytics, a
keyword/SERP/backlink provider, or a local-SEO platform. Departments are subagents
with a fixed tool list and cannot call them — so the **orchestrator** (the main
session running `/seo-pipeline`, `/seo-audit` or `/aeo-plan`) pulls the data once and
saves it where departments already look.

1. **Find out what is connected.** Look for tools whose names mention search console,
   analytics, keywords, SERP, backlinks, business listings, local rank, or AI/LLM
   mentions. None → skip this section silently; it is optional.
2. **Ask before spending.** Many of these providers bill per call. Tell the user
   which connector you would call and for what (one line each), and proceed only on a
   yes. Read-only calls against the client's own Search Console or analytics account
   need the same yes — it is their data.
3. **Pull the minimum that changes a finding:**

   | Question | Pull |
   |---|---|
   | What already ranks, and what is close? | Search Console: queries × pages, last 3–6 months |
   | Are AI answers showing or citing the site? | Search Console generative-AI report; Bing AI Performance; an LLM-mentions query for the brand |
   | Who links to the client and to its competitors? | Referring domains + anchors + lost links, client and 2–3 competitors |
   | Which keywords are worth targeting? | Volume and difficulty for the candidate list only — not a bulk dump |
   | What ranks for a head term? | One SERP snapshot per term, in the client's market |
   | Local: where does the listing appear, are listings consistent? | Rank grid for the main services; citation audit; review summary |

4. **Save it.** Write each response to `seo-data/` as CSV or JSON, plus one
   `seo-data/_sources.md` line per file: connector, query, market/locale, date pulled.
   From then on it is ordinary owned data: departments cite `file (date pulled)`.
5. **Never write through a connector.** Audits read. Publishing, editing listings,
   changing campaigns or posting anything is out of scope whatever the connector
   allows.
6. A connector that fails or is refused → note it under Could Not Verify and carry on.
