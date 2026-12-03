# SEO/GEO Audit Report Template

The default output format for a full audit. Keep the section order; leave a section
out only when it does not apply (say "not applicable -- no physical locations"
rather than deleting silently).

## 1) Executive Summary

- **Technical score: X.X / 10** -- measured by `seo-scan.py` on YYYY-MM-DD from
  [rendered HTML of N pages | a live crawl of N pages | source only]. After the fixes
  that need no decision: **X.X / 10**.
- **Department scores** (each department's judgement of its own area):

| Department | Score /10 | One-line verdict |
|---|---|---|
| Technical SEO | | |
| On-Page | | |
| Structured Data | | |
| Performance | | |
| GEO/AEO | | |
| Authority & Off-Site | | |
| Local SEO *(if applicable)* | | |
| Content Strategy | | |

- **Top 3 blockers:**
  1. ...
  2. ...
  3. ...
- **Data coverage:** which owned-data sources were provided; N% of findings
  data-backed vs inferred; the single most valuable missing export.
- **Decisions needed from the client:** business calls no department could make
  (AI-training policy, which host is canonical, whether a blocked section is
  deliberate).

The technical score measures deterministic checks. It is not a ranking prediction;
content quality, authority and field performance are judged in the sections below.

---

## 2) Severity + Priority Matrix

Every finding, one row, highest priority first within each severity.

| ID | Finding | Severity (Critical/Important/Nice) | Impact (1-5) | Effort (1-5) | Evidence class (data-backed/inferred) | Confidence (Standards-based/Widely observed/Experimental) | Priority score | Source IDs |
|---|---|---|---|---|---|---|---|---|
| F-01 | Example issue | Critical | 5 | 2 | data-backed | Standards-based | 2.50 | TECH-01, GEO-03 |

### Priority score formula

`Priority score = Impact / Effort`

Rank within each severity bucket. At equal scores, a data-backed finding comes before
an inferred one.

---

## 3) Findings by Domain

For each finding:

- **Finding:** what is wrong, in one sentence
- **Evidence:** `file:line`, URL + observed value + date, or data file + date range
- **Why it matters:** the consequence
- **Recommendation:** specific and implementable, in the site's own stack
- **Scanner check:** the check ID when the scanner measures it (`fix-playbook.md#id`)
- **Confidence:** tier
- **Owner / ETA:** role and date class

### Technical SEO
### On-Page SEO
### Structured Data
### Performance & Rendering
### GEO/AEO
### Authority & Off-Site
### Local SEO *(if applicable)*
### Content Strategy
### Competitive position *(if competitors were audited)*

---

## 4) 30/60/90-Day Plan

Respect dependencies: crawl access before content, rendering before copy polish, the
measurement baseline in the first 30 days.

### 0-30 days (Critical items, quick wins, baseline)
- [ ]

### 31-60 days (structural)
- [ ]

### 61-90 days (content and authority at scale)
- [ ]

Anything beyond 90 days goes in the backlog appendix, not here.

---

## 5) Measurement Plan

Follow `aeo-measurement-template.md`.

- Baseline date:
- Technical score baseline (and the `--save` file):
- Search Console: clicks / impressions / branded queries:
- Search Console generative-AI impressions:
- Bing AI Performance citations:
- AI-referred sessions and conversions:
- Prompt set size and engines sampled:
- Mention rate / citation rate baseline (with sample sizes):
- Core Web Vitals (field) baseline:
- Review date:

---

## 6) Could Not Verify

Everything that was not fetched, read or measured, with the reason. For a URL-only
audit this includes rendering strategy, redirect configuration and anything else that
needs code access.

- [item] -- [why]

---

## 7) Risks & Assumptions

- **Assumptions made:**
- **Risks if unaddressed:**
- **Dependencies:**
- **Departments that did not report:**
- **Conflicts between departments and how they were ruled:**

---

## 8) Data Request for the Next Cycle

One deduplicated list, most valuable first. Each line: the exact export, and what it
would confirm or change.

- [ ]

---

## 9) Validation Checklist

- [ ] Every finding cites evidence
- [ ] Every recommendation carries a confidence tier; numeric claims carry a source and date
- [ ] Measured scores are labelled measured; judged scores are labelled judged
- [ ] Priorities are ranked by impact/effort
- [ ] Owners and ETAs assigned
- [ ] Measurement baseline defined
- [ ] Nothing unverified appears as a finding

---

## Appendices

- **A. Backlog** -- items parked beyond 90 days
- **B. Traceability** -- merged finding ID -> the department finding IDs it came from
- **C. Scorecard** -- the scanner's full output, unedited
