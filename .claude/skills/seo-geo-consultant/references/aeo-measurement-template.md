# AEO Measurement Template (Quarterly)

How to measure whether a brand is shown, mentioned and cited in AI answers — and how
to tie changes to actions. Doctrine and sources: `geo-optimization.md` (§12 for the
reporting products, §14 for sources). Facts dated **December 2026**.

Order of trust: **first-party reports → analytics and logs → prompt sampling.** Start
with what the platforms measure about the client's own site; sample prompts for what
they do not report.

## 1) First-party sources (set these up first)

| Source | Reports | Baseline to record |
|---|---|---|
| Google Search Console → Search generative AI performance | Impressions in AI Overviews and AI Mode by page, country, device, date (no clicks; data from 18 May 2026) | Impressions per month; top 20 pages |
| Bing Webmaster Tools → AI Performance | Citations in Copilot and Bing AI answers, grounding queries, cited pages, citation share (no clicks) | Citations per month; top grounding queries; top cited pages |
| Analytics | Sessions and conversions from `chatgpt.com`, `perplexity.ai`, `copilot.microsoft.com`, `gemini.google.com`, `claude.ai` (create one channel group for them) | Sessions and conversions per month, per source |
| Server / CDN logs | Requests by AI crawler user agent, and the status each gets | Requests per crawler; share of non-200 responses |
| Search Console → Performance, branded queries | Demand for the brand itself | Branded impressions and clicks per month |

A site with none of these has no measurement. Setting them up is finding number one.

## 2) Prompt set

Track 20–30 prompts the ideal customer would actually type, split across intent:

- **Category** — "What is [category]?", "How does [category] work?"
- **Commercial** — "Best [category] for [audience]", "[category] under [budget]"
- **Comparison** — "[Brand] vs [competitor]", "[competitor] alternatives"
- **Problem** — "How do I [task the product solves]?"
- **Brand** — "Is [Brand] any good?", "[Brand] pricing"
- **Local** (local businesses) — "best [service] near [area]", "[Brand] opening hours"

Take the wording from sales calls, support tickets and Search Console queries — not
from what the client wishes people asked. For each prompt store:

| Field | Description |
|---|---|
| Prompt ID | Stable identifier |
| Prompt text | Exact phrasing |
| Intent | Category / Commercial / Comparison / Problem / Brand / Local |
| Priority | P1 / P2 / P3 |
| Owning page | The URL that should answer it (or NEW) |

Keep the set fixed for at least two quarters; changing prompts breaks the trend.

## 3) Sampling protocol

AI answers vary between runs, accounts, locations and days. A single run is an
anecdote.

- **Engines:** Google AI Overviews, Google AI Mode, ChatGPT (with search), Perplexity,
  Copilot. Add Gemini and Claude when the client's audience uses them.
- **Runs:** each prompt at least 3 times per engine, in a fresh logged-out session or
  a clean account, in the client's market and language.
- **Record every run:**

| Date | Engine | Prompt ID | Run | Answer shown? | Brand mentioned? | Brand cited (linked)? | Position among brands | Competitors named | Cited URLs | Details correct? |
|---|---|---|---|---|---|---|---|---|---|---|

- "Details correct?" matters most for local and pricing prompts: a wrong phone
  number or price is a finding in itself.
- A tool or data connector can run the sampling; the same fields apply, and the
  tool's own "visibility score" is a vendor metric — report the underlying counts.

## 4) Metrics

| Metric | Definition |
|---|---|
| **Mention rate** (Share of Model) | Runs where the brand is named ÷ all runs. By engine and overall |
| **Citation rate** | Runs with at least one link to the client's domain ÷ all runs |
| **Competitor share** | The same two rates for each of 3–5 competitors, from the same runs |
| **Accuracy rate** | Runs that mention the brand with correct details ÷ runs that mention it |
| **Cited sources** | Which domains are cited most for the prompt set — the client's own pages, or third parties (`authority-offsite.md`) |
| **AI impressions / citations** | From Search Console and Bing (§1) |
| **AI-referred sessions and conversions** | From analytics (§1) |

Report rates with their sample size ("mentioned in 14 of 90 runs"), never as a bare
percentage, and never extrapolate a rate to "share of the market".

## 5) Action mapping

Every quarter, map what changed to what to do:

| Observation | Likely cause | Action | Owner | Deadline |
|---|---|---|---|---|
| Mentioned but never cited | The engines know the brand from third parties; the site's own pages are not the best source | Publish the page that answers the prompt directly; check it is indexable and quotable (`snippet-eligible`) | Content / Eng | YYYY-MM-DD |
| Competitors cited through review and comparison sites | Off-site presence gap | Listings, reviews, inclusion in the pages that rank (`authority-offsite.md`) | Marketing | YYYY-MM-DD |
| Wrong details in answers | Inconsistent listings or stale pages | Fix the source the engine cites; align listings (`local-seo.md`) | Marketing | YYYY-MM-DD |
| AI crawlers get 403s in the logs | CDN bot rule | Allow the search and user fetchers at the edge | Eng | YYYY-MM-DD |
| Impressions in Google's report, no AI-referred sessions | Shown but not clicked — normal for AI Overviews | Track conversions and branded search instead of sessions | Analytics | YYYY-MM-DD |

A change in a rate is a hypothesis about cause, not proof. One quarter is rarely
enough to separate an action's effect from the engines changing.

## 6) Confidence tiers

Tag every recommendation in the plan (`evidence-policy.md`):

- **Standards-based** — crawl access, indexability, snippet eligibility, setting up
  the first-party reports
- **Widely observed** — off-site mentions and reviews, answer-first content, freshness
- **Experimental** — anything promising a citation outcome from a specific tactic

## 7) Governance

- Evidence standards: `evidence-policy.md`
- Report format: `audit-report-template.md`
- Where the data lives: `seo-data/` (`owned-data-guide.md`)
