# GEO (Generative Engine Optimization) Playbook

How pages get found, quoted and cited by AI answers -- Google AI Overviews and AI
Mode, ChatGPT search, Perplexity, Copilot, Claude -- and what a site can do about it.

**Read this first.** GEO is the highest-hype corner of SEO. Every claim below carries
a confidence tier from `evidence-policy.md` and, where it is a number, a source in
[Sources](#sources). Platform facts are dated **December 2026**; anything older than
six months when you read it should be re-checked before it goes into a client report.

## Contents
1. [How AI search finds and cites pages](#how-it-works)
2. [What the engines say they want](#official)
3. [Writing content that gets cited](#content)
4. [What has been measured](#measured)
5. [E-E-A-T](#eeat)
6. [AI crawler access](#crawlers)
7. [Controls: snippets, opt-outs, content signals](#controls)
8. [Rendering](#rendering)
9. [llms.txt](#llms-txt)
10. [Freshness](#freshness)
11. [Off-site presence](#off-site-geo)
12. [Measuring](#measurement)
13. [Platform notes](#platforms)
14. [Sources](#sources)

---

## 1. How AI search finds and cites pages <a name="how-it-works"></a>

An AI answer is retrieval plus generation: the system searches an index, reads the
passages it retrieved, writes an answer and links some of what it read. Three things
have to be true for a page to be cited, in this order:

1. **It can be fetched.** The crawler is not blocked by robots.txt, by the CDN, or by
   content that only exists after JavaScript runs ([§6](#crawlers), [§8](#rendering)).
2. **It is in the index the engine retrieves from, and it may be quoted.** For Google
   that is the ordinary Search index; a page must be indexed and eligible for a
   snippet ([§7](#controls)).
3. **It is the best available answer to one of the queries the engine actually ran.**
   Engines rewrite a prompt into several narrower searches ("query fan-out"), so the
   page that gets cited is often one that answers a sub-question precisely, not the
   page that ranks for the head term.

Which index: Google AI Overviews and AI Mode use Google's index and ranking systems
[Standards-based -- S1]. Copilot uses Bing's. ChatGPT search uses OpenAI's own index
plus third-party search providers, of which Bing is the one OpenAI names
[Standards-based for "third-party providers incl. Bing" -- S6; observational studies
also find Google results in the mix -- Experimental, S7]. Perplexity and Claude crawl
with their own bots ([§6](#crawlers)).

The practical consequence: **there is no separate "AI index" to optimise for.** A page
that cannot rank in Google or Bing is rarely available to be cited by the systems
built on them.

---

## 2. What the engines say they want <a name="official"></a>

Google published official guidance in May 2026 -- *Optimizing your website for
generative AI features on Google Search* [S1]. Its position, which should frame every
GEO conversation with a client:

- Optimising for generative AI search **is SEO**: the same index, the same ranking
  systems, the same fundamentals. [Standards-based -- S1]
- You do **not** need llms.txt files or other "special" machine-readable files or
  markup, you do not need to "chunk" content into small pieces, and seeking
  inauthentic "mentions" is spam that Google's systems are built to discount.
  [Standards-based -- S1; trade coverage adds "no need to rewrite content for AI" and
  "no special AI schema" -- S1b]
- To be eligible as a supporting link in AI Overviews or AI Mode a page must be
  indexed and eligible to be shown with a snippet. There are no further technical
  requirements. [Standards-based -- S2]
- Visibility is measured in Search Console's generative AI performance report
  ([§12](#measurement)). [Standards-based -- S3]

Scope matters: this is Google speaking about Google. It says nothing about ChatGPT,
Perplexity, Claude or Copilot, none of which publish equivalent guidance. Where this
playbook goes beyond Google's statement it is tagged Widely observed or Experimental.

---

## 3. Writing content that gets cited <a name="content"></a>

None of this is special to AI. It is what makes a page easy to quote, for a person
skimming or for a retrieval system choosing a passage.

**Answer first.** Open each section with the direct answer, then support it.

- Do: "Data orchestration typically costs $2,000-$15,000 a month for a mid-size
  company, depending on data volume and the number of pipelines."
- Don't: "When thinking about the costs involved in data orchestration, there are
  many factors to consider..."

**Make sections stand alone.** A section a reader could lift out and still understand
-- its subject named, no "as mentioned above" -- is also one a retrieval system can
use. This is a readability goal, **not a word count**: no engine publishes a preferred
passage length, and Google says explicitly that chunking content is unnecessary [S1].
Do not split good prose into fragments to hit a number. The scanner reports section
lengths as information and flags only pages with no heading structure or a section
over 600 words under one heading.

**Name the thing.** State what the product, service or business *is* in one plain
sentence: "[Product] is a [category] that [does what] for [whom]." Entities stated
plainly are easier to match to a query than ones implied by marketing copy.

**Be specific and sourced.** In the one controlled study available, adding
statistics, quotations and citations of sources raised a page's visibility in
generated answers by up to about 40% [Widely observed -- S8: a 10,000-query academic
benchmark, relative visibility in a research engine, spot-checked on one commercial
engine]. Treat the direction as real and the percentage as a lab number.

**Use real tables and lists for comparable data** -- prices, feature matrices, specs.
Text in an image is invisible. [Standards-based]

**Cover the sub-questions.** Because engines fan a prompt out into narrower searches,
a page (or a small cluster) that answers the follow-up questions -- cost, alternatives,
how it compares, who it is for -- has more ways to be retrieved. Plan them with
`content-strategy.md`.

---

## 4. What has been measured <a name="measured"></a>

Field studies, not platform documentation. All **Widely observed** at best: single
vendors, correlations, and a moving target.

| Finding | Source | What it does not show |
|---|---|---|
| About 12% of the URLs AI assistants cite rank in Google's top 10 for the prompt as typed (11% across Google and Bing) | S9: 15,000 long-tail prompts; ChatGPT, Gemini, Copilot, Perplexity; Aug 2025 | That rankings do not matter -- the engines searched *other* queries (fan-out). Perplexity overlapped most |
| Brand **mentions** across the web correlate with brand visibility in AI Overviews far more than backlinks do (Spearman 0.66 vs 0.22; referring domains 0.30) | S10: 75,000 brands, May 2025; a Dec 2025 follow-up found the same pattern for ChatGPT and AI Mode, with YouTube mentions strongest | Causation. Well-known brands are both mentioned more and cited more |
| AI-cited URLs are on average about 26% "fresher" than organic results -- but the average cited page is still roughly 2.9 years old | S11: 17 million citations, Jul 2025 | A cliff. Google AI Overviews did not show the preference at all |
| Having an llms.txt has no measurable relationship with being cited; most are never requested | S12 (about 300,000 domains) and S13 (137,000 sites; 97% of valid files unrequested in a month) | That the file is harmful. It is unused |

What to tell a client: rankings and brand presence are the measured drivers. Off-site
mentions are covered in `authority-offsite.md`.

---

## 5. E-E-A-T <a name="eeat"></a>

Experience, Expertise, Authoritativeness, Trust is how Google's quality raters
describe a trustworthy page [Standards-based as a quality concept; it is not a
score or a direct ranking factor]. For AI answers it matters the same way it does for
search: it is evidence that a page is worth ranking, and therefore worth retrieving.

- **Experience** -- first-hand material nobody else has: case studies with numbers,
  original data, photographs of the actual work.
- **Expertise** -- named authors with a bio page that says why they are qualified,
  linked from every article (`Person` / `ProfilePage` markup: `schema-templates.md`).
- **Authoritativeness** -- other sites describing the business accurately
  (`authority-offsite.md`).
- **Trust** -- real contact details, an About page, sources cited, dates shown,
  claims that match what the page offers.

Never fabricate any of it. An invented author, credential or review is a spam-policy
violation and, for a regulated client, a legal problem.

---

## 6. AI crawler access <a name="crawlers"></a>

### The crawlers

Three kinds matter, and they answer to different robots.txt tokens:

| Token | Operator | Kind | What blocking it does | Honours robots.txt |
|---|---|---|---|---|
| `Googlebot` | Google | search | Removes the site from Search **and** from AI Overviews / AI Mode (same index) | Yes |
| `Bingbot` | Microsoft | search | Removes the site from Bing and from Copilot's grounding | Yes |
| `OAI-SearchBot` | OpenAI | AI search index | Not shown in ChatGPT search answers (may still appear as a bare link) | Yes [S6] |
| `Claude-SearchBot` | Anthropic | AI search index | Reduced visibility and accuracy in Claude's search results | Yes [S5] |
| `PerplexityBot` | Perplexity | AI search index | Not surfaced in Perplexity results | Yes, per Perplexity [S14]; disputed by a CDN in Aug 2025 |
| `ChatGPT-User` | OpenAI | user-initiated fetch | A statement of intent only: OpenAI's docs say robots.txt rules "may not apply" to user-initiated fetches (wording changed 9 Dec 2025) | Not reliably [S6] |
| `Claude-User` | Anthropic | user-initiated fetch | Claude cannot fetch the page when a user asks about it | Yes [S5] |
| `Perplexity-User` | Perplexity | user-initiated fetch | Little: it "generally ignores robots.txt rules" | No [S14] |
| `GPTBot` | OpenAI | model training | Opts future content out of training. No effect on ChatGPT search | Yes [S6] |
| `ClaudeBot` | Anthropic | model training | Opts future content out of training (supports `Crawl-delay`) | Yes [S5] |
| `Google-Extended` | Google | control token (no crawler) | Opts out of Gemini model training and grounding. **Does not affect Search, AI Overviews or AI Mode** | Yes [S2] |
| `Applebot-Extended`, `CCBot`, `Amazonbot`, `meta-externalagent`, `Bytespider` | various | training / other | A licensing choice | Varies |

`seo-probe.py robots <origin>` prints the verdict per token with the deciding line.

**Training is a licensing decision, citation is a visibility decision.** Blocking
`GPTBot`, `ClaudeBot` and `Google-Extended` costs no search or citation visibility.
Blocking `OAI-SearchBot`, `Claude-SearchBot` or `PerplexityBot` removes the site from
those answers. Never change a client's training policy unasked.

### robots.txt

A site that wants to be cited needs nothing AI-specific:

```
User-agent: *
Allow: /
Disallow: /admin/
Disallow: /api/

Sitemap: https://yourdomain.com/sitemap.xml
```

The `*` group already admits every crawler in the table. Add a named group only to
treat a crawler *differently*:

```
# Search and citations stay open; training is declined.
User-agent: *
Allow: /
Disallow: /admin/

User-agent: GPTBot
User-agent: ClaudeBot
User-agent: Google-Extended
User-agent: CCBot
Disallow: /
```

**A named group replaces the `*` group for that crawler -- it does not add to it**
[Standards-based -- RFC 9309 §2.2.1]. This is the most common robots.txt mistake in
"AI-friendly" templates:

```
User-agent: *
Disallow: /admin/      # meant for everyone

User-agent: GPTBot
Allow: /               # GPTBot now ignores the group above: /admin/ is open to it
```

If a named group must exist and the crawler is not blocked outright, repeat every
`Disallow` in it. Consecutive `User-agent` lines share one group, so one block can
serve several crawlers. The scanner's `robots-groups` check finds dropped rules.

### The edge can refuse what robots.txt allows

robots.txt is a stated policy; the CDN or WAF enforces a separate one. One large CDN
has blocked AI crawlers by default on new sites since July 2025 and can prepend its
own managed rules to a site's robots.txt [Standards-based -- S15]. A client can be
"allowed" in robots.txt and refused with a 403 at the edge.

Measure it: `seo-probe.py bots <url>` fetches one URL as a browser, Googlebot,
Bingbot, GPTBot, OAI-SearchBot, ClaudeBot and PerplexityBot and reports differences
in status, content and head tags. Vendors verify their crawlers by IP range, so a
refusal of the probe's request is a **lead to confirm in the CDN's bot settings**,
not proof; a pass is real.

---

## 7. Controls: snippets, opt-outs, content signals <a name="controls"></a>

These decide whether an *indexed* page may be quoted. A page can rank and still be
barred from AI answers by one tag.

| Control | Where | Effect |
|---|---|---|
| `nosnippet`, `max-snippet:0` | robots meta / `X-Robots-Tag` | No text snippet in Google, and the page cannot be used as a source in AI Overviews or AI Mode [Standards-based -- S2] |
| `max-snippet:N` | same | Caps quoted text at N characters, in AI features too |
| `data-nosnippet` | HTML attribute on an element | Keeps that element's text out of snippets and AI answers; the rest of the page stays eligible. Bing supports it since Oct 2025 [S4] |
| `noarchive` | robots meta | Bing: the page is not used in Copilot answers or grounding [S4] |
| `nocache` | robots meta | Bing: Copilot may use only the URL, title and snippet [S4] |
| Search Console -> *Search generative AI* setting | property setting, invisible from outside | Opts the property out of AI Overviews, AI Mode and generative AI in Discover while staying in ordinary Search. Rolled out during 2026 after a UK regulator's decision; Google states it is not used as a ranking signal outside those features [S3b] |
| `Content-Signal: search=yes, ai-input=yes, ai-train=no` | robots.txt line | A stated preference, not a block. Published by a CDN (Sept 2025) and prepended to many sites' robots.txt; an IETF working group is standardising a similar signal, which Anthropic began recognising for training on 30 Oct 2026 [S5, S15]. `search=no` or `ai-input=no` asks AI search not to use the content |

The scanner's `snippet-eligible` check reads the first four from the rendered page.
The Search Console setting cannot be seen from outside: **ask the owner**, and record
the answer in the report.

Default for a site that wants visibility: no `nosnippet`, `max-snippet:-1`,
`max-image-preview:large`, no `noarchive`.

---

## 8. Rendering <a name="rendering"></a>

- Google renders JavaScript, with a delay and a failure rate [Standards-based].
- The AI crawlers fetch HTML and, as far as anyone has observed, do not run
  JavaScript [Widely observed]. A client-rendered page is an empty shell to them.
  Fixes: `react-spa-implementation.md`.
- **Head tags can arrive in the body.** Next.js 15.2+ streams `generateMetadata`
  output into `<body>` on dynamically rendered routes for every user agent outside a
  built-in list -- which contains Bingbot and the social scrapers but no AI crawler.
  Measured on Next.js 16.4.6: GPTBot, OAI-SearchBot, ClaudeBot and PerplexityBot all
  received `<title>`, canonical and robots meta after `</head>`. The scanner's
  `meta-in-head` check detects it; the fix is one config line
  (`nextjs-implementation.md` §3). [Standards-based for where the tags land; the
  effect on each AI crawler is Experimental -- none document how they treat head
  tags in the body. Google reads `rel=canonical` from the head only.]

---

## 9. llms.txt <a name="llms-txt"></a>

A proposed convention: a Markdown file at `/llms.txt` listing a site's key pages.

**Status: Experimental, with evidence against any search effect.** Google's AI
features do not use it [S1]; a Google search representative said in July 2025 there
were no plans to support it; two large studies found no relationship with AI
citations and that almost no crawler requests the file [S12, S13].

Where it has a real use: developer documentation that people point coding assistants
at. For a marketing site it is optional housekeeping.

Rules:
- The scanner reports `llms-txt` as **advisory** -- it never lowers the score, and
  `/seo-fix` creates one only when asked.
- Never present it to a client as a ranking or citation lever, and never bill for it
  as one.
- If you publish one, make it a faithful index of real pages -- titles and
  descriptions taken from the pages themselves. No question-and-answer stuffing, no
  competitor comparisons the site does not itself make:

```markdown
# YourBrand

> One sentence taken from the homepage: what it is and who it is for.

## Key pages
- [Page title](https://yourdomain.com/path): that page's meta description
```

---

## 10. Freshness <a name="freshness"></a>

AI assistants lean toward more recent pages, moderately: cited URLs averaged about
26% fresher than organic results in the one large study, while the *average* cited
page was still almost three years old and Google AI Overviews showed no preference
[Widely observed -- S11]. There is no evidence of a fixed "cliff" at any age.

- Update a page when its facts change -- prices, versions, statistics, screenshots --
  and change the visible date and `dateModified` together, only then.
- A date bumped on unchanged content is a false freshness signal; Google documents
  that it uses `lastmod` only when it is consistently accurate [Standards-based].
- Review cornerstone pages on a schedule the client can keep (quarterly is typical)
  and *record that nothing needed changing* rather than touching the date.

---

## 11. Off-site presence <a name="off-site-geo"></a>

Brand mentions on other sites are the strongest measured correlate of AI visibility
([§4](#measured)) and the half of GEO a site cannot fix in its own code. Directory
and review listings, community discussion, video, digital PR and entity consistency
are covered in **`authority-offsite.md`**; local listings in **`local-seo.md`**.

Google's guidance calls manufactured mentions spam [S1]. The work is earning accurate
descriptions of the business in places its customers actually read.

---

## 12. Measuring <a name="measurement"></a>

Use first-party data before prompt-sampling. Full framework:
`aeo-measurement-template.md`.

| Source | What it gives | Since |
|---|---|---|
| Google Search Console -> **Search generative AI performance** | Impressions inside AI Overviews and AI Mode (and a separate Discover report), by page, country, device, date. No clicks | Announced 3 Jun 2026; data from 18 May 2026 [S3] |
| Bing Webmaster Tools -> **AI Performance** | Citations in Copilot and Bing AI answers, the "grounding queries" behind them, per page; intents, topics and citation share were added in June 2026. No clicks | Public preview Feb 2026 [S16] |
| Analytics referrals | Sessions from `chatgpt.com` (ChatGPT adds `utm_source=chatgpt.com`), `perplexity.ai`, `copilot.microsoft.com`, `gemini.google.com`, `claude.ai` | -- |
| Server / CDN logs | Which AI crawlers fetch which URLs, and what status they get | -- |
| Prompt sampling | Whether the brand is mentioned or cited for a fixed prompt set, per engine | Manual or tooling |

Prompt sampling is noisy: the same prompt returns different answers on different
runs, accounts and locations. Run each prompt several times and report a rate, never
a single screenshot.

---

## 13. Platform notes <a name="platforms"></a>

| Engine | Retrieves from | First-party reporting | Note |
|---|---|---|---|
| Google AI Overviews / AI Mode | Google's index | Search Console gen-AI report | Standard SEO plus snippet eligibility. Local answers draw on Google Business Profile |
| Copilot | Bing's index | Bing Webmaster Tools AI Performance | Register in Bing Webmaster Tools; submit changes with IndexNow |
| ChatGPT search | Own index (OAI-SearchBot) + third-party providers | None | Do not block `OAI-SearchBot` |
| Perplexity | Own index + live fetches | None | Showed the highest overlap with Google's rankings [S9] |
| Claude | `Claude-SearchBot` index + `Claude-User` fetches | None | Anthropic's bots honour robots.txt [S5] |

Bing matters twice over: it feeds Copilot directly and is a named provider for
ChatGPT search. Verifying a site in Bing Webmaster Tools and enabling IndexNow is a
cheap, **Standards-based** step most sites skip.

---

## 14. Sources <a name="sources"></a>

Read in December 2026. Primary Google, OpenAI, Perplexity, Bing and CDN pages were
verified through their search-indexed text and trade coverage rather than fetched
directly; **re-read the primary page before quoting it to a client.**

| # | Source | Date |
|---|---|---|
| S1 | Google Search Central -- *Optimizing your website for generative AI features on Google Search* (`developers.google.com/search/docs/fundamentals/ai-optimization-guide`) | May 2026 |
| S1b | Trade coverage of S1 (Search Engine Land, Search Engine Journal, Search Engine Roundtable) | May 2026 |
| S2 | Google Search Central -- *AI features and your website* (`.../search/docs/appearance/ai-features`) | 2025, updated 2026 |
| S3 | Google Search Central Blog -- *Introducing Search Generative AI performance reports in Search Console* | 3 Jun 2026 |
| S3b | Reporting on the Search Console generative-AI control and the UK CMA decision that required it | Jun-Oct 2026 |
| S4 | Bing Webmaster Blog -- content controls for Bing Chat (Sept 2023), `data-nosnippet` support (Oct 2025), and the 2026 Webmaster Guidelines | 2023-2026 |
| S5 | Anthropic Help Center -- *Does Anthropic crawl data from the web, and how can site owners block the crawler?* (fetched directly) | read Dec 2026 |
| S6 | OpenAI -- *Overview of OpenAI Crawlers* (`developers.openai.com/api/docs/bots`) | revised 9 Dec 2025 |
| S7 | Reverse-engineering and overlap studies of ChatGPT's search providers (trade press) | 2025-2026 |
| S8 | Aggarwal et al., *GEO: Generative Engine Optimization*, ACM KDD | 2024 |
| S9 | Ahrefs -- *Only 12% of AI Cited URLs Rank in Google's Top 10 for the Original Prompt* | Aug 2025 |
| S10 | Ahrefs -- *An Analysis of AI Overview Brand Visibility Factors (75K Brands Studied)* and its Dec 2025 follow-up | May / Dec 2025 |
| S11 | Ahrefs -- *AI Assistants Prefer to Cite "Fresher" Content (17 Million Citations Analyzed)* | Jul 2025 |
| S12 | SE Ranking -- llms.txt and AI citations, about 300,000 domains (via Search Engine Journal) | late 2025 |
| S13 | Ahrefs -- *We Analyzed 137K Sites: 97% of llms.txt Files Never Get Read* | 2026 |
| S14 | Perplexity -- crawler documentation (`docs.perplexity.ai`) | read Dec 2026 |
| S15 | Cloudflare -- default AI-crawler blocking (Jul 2025) and *Content Signals Policy* (Sept 2025) | 2025 |
| S16 | Bing Webmaster Blog -- *Introducing AI Performance in Bing Webmaster Tools Public Preview* and the June 2026 update | Feb / Jun 2026 |
