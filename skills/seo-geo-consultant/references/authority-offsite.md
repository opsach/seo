# Authority & Off-Site

What the rest of the web says about a business: links, mentions, reviews, listings,
entity consistency. The third pillar of SEO beside technical and content -- and the
one a site cannot fix in its own code. Read this when auditing off-site presence, a
backlink profile, brand reputation, or "why do competitors get cited and we don't".

Platform and study facts are dated **December 2026**; sources `[S…]` are in
`geo-optimization.md` §14.

## 1. What is known

- **Links are a ranking signal.** Google documents this and maintains spam policies
  against manufacturing them. How much any one link is worth is not published.
  [Standards-based for the existence of the signal; any "X links = Y rankings" claim
  is Experimental.]
- **Mentions track AI visibility more closely than links do.** Across 75,000 brands,
  web mentions of a brand correlated with its visibility in AI Overviews at 0.66,
  against 0.22 for backlinks and 0.30 for referring domains; a follow-up found the
  same pattern for ChatGPT and AI Mode, with YouTube mentions strongest.
  [Widely observed -- S10: one vendor, Spearman correlations. Famous brands are both
  mentioned more and cited more: this is not proof that adding mentions adds
  citations.]
- **AI answers are assembled from third-party pages.** Only about one in eight URLs
  cited by AI assistants ranks in Google's top 10 for the prompt as typed [S9]: the
  cited pages are often reviews, comparisons, forum threads and directories.
- **Manufactured authority is spam.** Google's guidance on AI features names seeking
  inauthentic mentions as something its systems discount [S1], alongside the
  long-standing link-spam policy. [Standards-based]

What follows from it: the goal is that an accurate description of the business
exists where its customers and the engines actually look -- not a link count.

## 2. Two evidence modes

Say which one the audit ran in. Never present mode B as mode A.

**A. With data** -- a backlink export (Ahrefs, Semrush, Majestic, Moz) in `seo-data/`,
or a data connector pulled by the orchestrator (`owned-data-guide.md` §5). Findings
are *data-backed* and cite file and date range.

**B. Without data** -- search-based spot checks. Findings are *inferred* and limited
to what a search shows: whether a profile, review page, article or listing exists
and what it says. No statement about link counts, domain authority, traffic or
"toxicity" is possible in this mode. Put the export in Data Requests.

Third-party authority scores (DR, DA, AS, TF) are each vendor's own estimate: quote
them with the vendor's name, never as a Google metric.

## 3. The audit

### 3.1 Brand search
Search the brand name, and brand + "reviews", brand + "pricing", brand + "vs".

- Does the site rank first for its own name, with a sensible title and description?
- What else is on the first page -- profiles the business controls, reviews, press,
  a competitor's comparison page, a complaint?
- Is anything inaccurate, outdated or hostile ranking there?

This is the page a prospect sees, and the same material an AI assistant summarises
when asked about the brand.

### 3.2 Entity consistency
- Every profile in the site's `sameAs` exists, is claimed, and gives the same name,
  description, category, logo and URL as the site.
- Profiles the business has but does not list (and listings it does not control).
- Old names, old domains, old addresses still circulating.
- A knowledge panel or encyclopedia entry exists only where the business is
  genuinely notable. Never recommend creating one to order.

### 3.3 Independent mentions
- Coverage in industry publications, local press, partner and customer sites,
  podcasts, conference pages.
- Mentions with no link (worth a polite request) and links to pages that now 404
  (worth a redirect -- hand the URL to Technical).
- Where competitors are covered and the client is not: the realistic PR target list.

### 3.4 Reviews
On the platforms that matter for the category -- software directories for SaaS,
consumer review sites for retail and services, Google and the vertical directories
for local businesses (`local-seo.md`):

- Present? How many, how recent, what average?
- Does the owner reply, especially to criticism?
- Are the claims on the site ("rated 4.8") consistent with what the platforms show?

Fake, gated or undisclosed-incentive reviews break every platform's policy and
consumer-protection law in the US and UK. Never recommend them; flag them if found.

### 3.5 Comparison and "best of" pages
For the category's head queries ("best [category] for [audience]", "[competitor]
alternatives"), which third-party pages rank, and is the client on them? These pages
are frequent AI citations.

Legitimate routes in: being genuinely reviewable (a free tier, a demo, a press kit),
asking to be considered, supplying accurate data. Paying for placement that is not
labelled as sponsored is a link scheme.

### 3.6 Community and video
Where the audience actually discusses the category -- forums, Reddit, Stack Overflow,
GitHub, YouTube, industry groups.

- Is the brand discussed at all? Accurately?
- Do staff answer questions under their own names, disclosing who they are?
- Is there video that shows the product or service doing its job?

Never recommend astroturfing -- undisclosed accounts, seeded threads. It is detected,
it is a platform violation, and it is the "inauthentic mention" Google names.

### 3.7 Link profile (mode A only)
From the export:

| Look at | Healthy | Finding |
|---|---|---|
| Referring domains over time | Steady growth | A cliff (a migration that dropped redirects), or a spike from one network |
| Relevance | Sites in or near the industry and region | Unrelated foreign directories, link farms, hacked pages |
| Anchor text | Mostly brand and URL, some topical | Dominated by exact-match commercial keywords |
| Target pages | A spread across the site | Everything to the homepage; strong links pointing at 404s or redirected URLs |
| Follow / sponsored / ugc | Paid placements marked `sponsored` | Paid links passing as editorial |
| Competitor gap | -- | Domains linking to two or more competitors and not the client |

**Lost and broken links first:** a link to a URL that now 404s is authority already
earned and currently wasted. A redirect recovers it -- usually the cheapest
high-value off-site fix there is.

**Disavow is not routine maintenance.** Google says the disavow tool is for sites
with a manual action for unnatural links, or a large number of paid or manipulative
links the site itself created. Do not recommend disavowing ordinary low-quality links.

### 3.8 Risk check
- Search Console -> Manual actions (ask the owner; it is not visible from outside).
- Tactics in use that current spam policies name: bought links, link exchanges at
  scale, private blog networks, expired-domain repurposing, mass-produced pages
  published for search alone, third-party content published on the site to borrow
  its reputation.

A risk finding outranks an opportunity finding.

## 4. Judging a gap

For every gap against a competitor, say which kind it is:

- **Structural** -- ten years of press and a household name. Not closable this
  quarter; plan around it (niche, long tail, local).
- **Executional** -- they are on four review platforms and answer every review; the
  client is on one. Closable with ordinary effort.

Roadmaps built on closing structural gaps fail.

## 5. What the plan usually contains

1. Reclaim: redirect 404s that have links; fix inconsistent profiles and stale listings.
2. Claim: the missing profiles and directory listings customers actually use.
3. Reviews: a standing, honest request process and an owner who replies.
4. Earn: something worth citing -- original data, a tool, a useful guide -- and a
   short list of publications that would plausibly want it.
5. Participate: named staff answering real questions where the audience is.
6. Measure: branded search volume and impressions (Search Console), referring
   domains (the export), mentions and citations (`aeo-measurement-template.md`).

Every item is a recommendation for people to carry out. None of it is automatable
without becoming the spam it is meant to replace.

## 6. Data requests worth making

| Export | What it settles |
|---|---|
| Backlink export: referring domains + anchors + lost links, for the client | §3.7 entirely |
| The same for two or three competitors | The link gap |
| Search Console: Links report, Manual actions, branded vs non-branded queries | Google's own view; penalties; brand demand |
| Review platform exports | Volume, recency, response rate |
| Brand-monitoring or AI-visibility tool exports | Mentions and citations over time |
