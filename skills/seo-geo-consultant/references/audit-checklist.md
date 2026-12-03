# SEO/GEO Audit Checklist

The item-by-item scope of a full audit. Work through the sections that apply, note
the observed state of each item, and classify issues Critical / Important /
Nice-to-have.

**How to read an item**

- `[scan: id]` -- `seo-scan.py` measures it (check ID). Start from the scorecard;
  do not re-derive by eye what was measured.
- `[probe]` -- `seo-probe.py` reports it for a live URL.
- No tag -- judgement: read the page, the code or the client's data.
- Items are **Standards-based** unless tagged *(Widely observed)* or *(Experimental)*
  -- see `evidence-policy.md`.

## Who owns what

One department per section. A department that notices something outside its sections
writes a one-line handoff, never a finding.

| § | Section | Department | Applies |
|---|---|---|---|
| 1 | Crawl & index | Technical SEO | always |
| 2 | On-page | On-Page | always |
| 3 | Social sharing | On-Page | always |
| 4 | Structured data | Structured Data | always |
| 5 | Performance & rendering | Performance | always |
| 6 | AI search (GEO) | GEO/AEO | always |
| 7 | Authority & off-site | Authority & Off-Site | always |
| 8 | Local SEO | Local SEO | businesses with premises or a service area |
| 9 | E-commerce | Technical (9a), Structured Data (9b), On-Page (9c) | shops |
| 10 | International | Technical SEO | more than one language or country |
| 11 | User-generated & dynamic content | Technical SEO | UGC, search, facets |
| 12 | Site migrations | Technical SEO | a redesign, replatform, domain or URL change -- planned or recent |
| 13 | Measurement readiness | Discovery records it; Roadmap plans it | always |
| 14 | Deliverable quality gates | Roadmap Director | always |

---

## 1. Crawl & index

### robots.txt
- [ ] `/robots.txt` is served with HTTP 200 as plain text (a 5xx robots.txt stops Google crawling the whole site) `[scan: robots-present]`
- [ ] It parses cleanly -- no misspelt fields, no rules above the first `User-agent` `[scan: robots-syntax]`
- [ ] Googlebot and Bingbot are not blocked at `/` `[scan: robots-search-open]`
- [ ] No named group silently drops the `*` group's `Disallow` rules `[scan: robots-groups]`
- [ ] No CSS, JS or image paths needed for rendering are disallowed
- [ ] It names the sitemap with an absolute URL `[scan: robots-sitemap]`
- [ ] It is not used to hide pages from the index (a disallowed URL can still be indexed without its content -- that is what `noindex` is for)

### Sitemap
- [ ] An XML sitemap is served and lists production URLs `[scan: sitemap-present]`
- [ ] It lists only URLs that return 200, are indexable and are their own canonical `[scan: sitemap-urls]`
- [ ] Every indexable page type is in it `[scan: sitemap-urls]`
- [ ] `lastmod` is a real change date or absent -- never the build time `[scan: sitemap-lastmod]`
- [ ] Under 50,000 URLs and 50 MB per file; larger sites use a sitemap index
- [ ] Submitted in Google Search Console and Bing Webmaster Tools

### Indexing controls
- [ ] No sitewide or accidental `noindex` -- meta robots, `googlebot` meta, `X-Robots-Tag`, including the value `none` `[scan: noindex-sitewide]`
- [ ] The framework's production base URL is configured, so canonicals, sitemap entries and share images resolve to the production host `[scan: base-url]`
- [ ] Every indexable page has exactly one absolute, self-referencing canonical `[scan: canonical]`
- [ ] No shared layout points every page's canonical at the homepage `[scan: canonical]`
- [ ] Title, canonical and robots meta are in `<head>` of the HTML the server sends `[scan: meta-in-head]`
- [ ] robots.txt, `noindex`, canonicals and the sitemap agree (no noindexed or disallowed URL in the sitemap; no canonical pointing at a noindexed or redirecting URL)
- [ ] Thin or duplicate system pages are noindexed or consolidated: internal search results, tag/date archives, filtered listings, print views

### Hosts, redirects and status codes
- [ ] `http://` and `https://`, with and without `www`, end at one https origin `[scan: host-canonical]`
- [ ] Redirects are 301/308 and reach the final URL in one or two hops `[probe: redirects]`
- [ ] An unknown URL returns 404 or 410 -- at the top level, inside each section, and for a missing file `[scan: not-found]`
- [ ] No internal link points at a 404, a 5xx or a redirect `[scan: links-internal]`
- [ ] No indexable page is an orphan (linked from nowhere) `[scan: links-internal]`
- [ ] Removed pages with traffic or backlinks redirect to their closest replacement, not to the homepage

### URLs
- [ ] Short, lowercase, hyphenated, descriptive, stable
- [ ] One trailing-slash policy; the other form redirects
- [ ] Parameters that do not change content (tracking, session, sort) do not create indexable duplicates
- [ ] Links are real `<a href>` elements -- not `onclick` handlers, `javascript:` or `#` `[probe: page]`

### Larger sites
- [ ] Pagination pages are crawlable and self-canonical (not canonicalised to page 1), and deep pages are reachable in a few clicks
- [ ] Faceted navigation does not generate unbounded crawlable URL combinations
- [ ] Server logs or Search Console crawl stats show crawl spent on indexable pages, not on parameters, redirects and errors

## 2. On-page

### Titles and descriptions
- [ ] Every page has a `<title>`, unique across the site `[scan: title, title-unique]`
- [ ] Titles lead with the page's topic and end with the brand; roughly 50-60 characters *(Widely observed -- engines truncate by pixel width; the scanner flags outside 15-65)*
- [ ] No starter or placeholder titles ("Home", "Create Next App") `[scan: title]`
- [ ] Every page has one meta description, unique, that says what the page offers; roughly 120-160 characters *(Widely observed; not a ranking factor -- it is the snippet people read)* `[scan: description, description-unique]`
- [ ] `<html lang>` matches the language of the copy `[scan: html-lang]`
- [ ] A mobile viewport meta tag is present `[scan: viewport]`
- [ ] A favicon is declared `[scan: favicon]`

### Headings and content
- [ ] One `<h1>` that names the page's topic *(Widely observed convention; several H1s are valid HTML)* `[scan: h1]`
- [ ] Headings describe the sections under them and are not used for styling alone
- [ ] The page answers the query it targets -- judged against what currently ranks for it, not against a word count (search engines do not use word count as a signal)
- [ ] The page's main point is stated in its first paragraph
- [ ] No near-duplicate pages competing for one query (consolidate: `content-strategy.md` §6)
- [ ] Thin pages (the scanner lists pages under 250 words) are improved, merged or noindexed

### Images
- [ ] Every `<img>` has an `alt` attribute: descriptive for content, empty for decoration `[scan: img-alt]`
- [ ] File names describe the image
- [ ] Images carry `width` and `height` (or an aspect ratio) `[scan: img-dimensions]`

### Internal linking
- [ ] Important pages are within three clicks of the homepage
- [ ] Anchor text describes the destination ("pricing for clinics", not "click here")
- [ ] Money pages (product, service, pricing) receive the most internal links
- [ ] Breadcrumbs exist where the site has a hierarchy
- [ ] Internal links are not `rel="nofollow"`

## 3. Social sharing

- [ ] `og:title`, `og:description`, `og:type` on every page `[scan: og-tags]`
- [ ] `og:url` is the canonical URL; `og:site_name` is set
- [ ] An absolute `og:image` of about 1200x630 on the production host, on every page -- and the image loads (200, an image type) `[scan: og-image]`
- [ ] `twitter:card` is set (`summary_large_image` when there is an image) `[scan: twitter-card]`

## 4. Structured data

Status of each type as a Google feature: `schema-templates.md` §1.

- [ ] Every JSON-LD block parses `[scan: schema-valid]`
- [ ] Homepage carries an Organization-type entity and a `WebSite`, each with `name` and `url` `[scan: schema-org]`
- [ ] Article-like pages carry `Article`/`BlogPosting` with `headline`, `datePublished`, `author` `[scan: schema-article]`
- [ ] JSON-LD injected through `dangerouslySetInnerHTML`/`set:html`/`v-html` escapes `<` `[scan: schema-escape]`
- [ ] JSON-LD is in the server HTML, not injected after load
- [ ] One Organization identity, referenced by `@id` everywhere; `sameAs` lists only real profiles
- [ ] Page types carry the right type: `Product` + `Offer` where there is a price, `SoftwareApplication` on app pages, `BreadcrumbList` on interior pages, `ProfilePage`/`Person` on author pages, `LocalBusiness` for local businesses
- [ ] Every marked-up value is visible on the page and true (no invented ratings, prices, hours, credentials)
- [ ] No `aggregateRating` on the site's own `Organization`/`LocalBusiness` entity (self-serving reviews earn no stars)
- [ ] No two plugins or templates emit the same type for one page
- [ ] Nobody has been promised a rich result from retired markup: `FAQPage` (ended May 2026), `HowTo` (2023), `SearchAction` sitelinks box (Nov 2024)

## 5. Performance & rendering

- [ ] **Field data first:** Core Web Vitals from CrUX / PageSpeed Insights for the key templates -- LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 at the 75th percentile. No field data -> say so; lab numbers are an estimate
- [ ] Primary content is in the server's HTML, not injected by JavaScript `[scan: server-rendered]`
- [ ] Time to first byte is within the "good" range (<= 0.8 s) for uncached pages `[probe: page -- one sample, indicative]`
- [ ] The LCP element (usually the hero image or headline) is in the initial HTML, is not lazy-loaded, and is prioritised (`fetchpriority="high"` or a preload)
- [ ] Images below the fold are lazy-loaded; images are served in a modern format at the size displayed
- [ ] No `<script src>` in `<head>` without `async` or `defer` `[scan: scripts-blocking]`
- [ ] Third-party scripts (tag managers, chat, A/B tools) are justified, loaded late, and measured
- [ ] Web fonts use `font-display: swap` (or are self-hosted with a matched fallback) `[scan: font-display]`
- [ ] Space is reserved for images, embeds, ads and consent banners (no layout shift)
- [ ] HTML, CSS and JS are compressed and static assets are cached `[probe: page]`
- [ ] Next.js projects use `next/image` and `next/font` `[scan: next-image]`

## 6. AI search (GEO)

Doctrine and sources: `geo-optimization.md`.

### Access
- [ ] AI search crawlers and user-initiated fetchers are not blocked in robots.txt (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `ChatGPT-User`, `Claude-User`) `[scan: ai-crawlers]`
- [ ] The CDN or WAF does not refuse them either `[probe: bots]` *(a refusal of the probe is a lead to confirm in the CDN dashboard)*
- [ ] The training-crawler policy (`GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot`) is a decision someone made, not a default
- [ ] Pages may be quoted: no `nosnippet`, `max-snippet:0`, `noarchive` or `nocache` unless deliberate `[scan: snippet-eligible]`
- [ ] The Search Console *Search generative AI* setting has not opted the property out of AI Overviews and AI Mode -- **ask the owner**; it is invisible from outside
- [ ] No `Content-Signal: ... search=no` or `ai-input=no` line added by a CDN `[probe: robots]`
- [ ] Content is server-rendered and head tags reach non-JavaScript crawlers in `<head>` `[scan: server-rendered, meta-in-head]`

### Content
- [ ] Each key page states plainly what the product, service or business is, for whom
- [ ] Sections open with the answer and stand on their own *(Widely observed; a readability goal, not a word count)*
- [ ] Claims are specific and sourced: numbers, named sources, original data *(Widely observed)*
- [ ] Comparable data (prices, features, specs) is in real tables or lists, not images
- [ ] The questions a buyer asks next -- cost, alternatives, comparisons, fit -- are answered somewhere on the site
- [ ] Articles have a named author with a bio page; the site has real About and contact pages
- [ ] Dates are visible and true; `dateModified` changes only when the content does

### Not required
- [ ] Nobody is being sold `llms.txt`, "AI schema", content chunking or bought mentions as a visibility lever *(Experimental at best; Google's own guidance says they are unnecessary)* `[scan: llms-txt -- advisory]`

## 7. Authority & off-site

Doctrine: `authority-offsite.md`. Without a backlink export most items are judged
from search results; say which.

- [ ] Branded search: the site ranks first for its own name, with accurate title, description and (where earned) sitelinks
- [ ] The business is described accurately on the profiles and listings customers see first (the first page for the brand name)
- [ ] `sameAs` profiles exist, are claimed, and say the same thing as the site (name, description, category, URL)
- [ ] Independent sources mention the brand: press, industry publications, partner and customer sites *(Widely observed -- mentions correlate with AI visibility more than links do)*
- [ ] Review profiles exist on the platforms that matter in the category, with recent reviews and owner replies
- [ ] The brand appears in the comparison and "best of" pages that rank for category queries
- [ ] Referring domains: growing, relevant, not concentrated in one network `[needs a backlink export]`
- [ ] No manufactured links or mentions: paid links without `rel="sponsored"`, link exchanges at scale, private networks, purchased "mentions"
- [ ] Lost links to moved or deleted pages are reclaimed with redirects `[needs a backlink export]`
- [ ] Competitors' linking domains the client lacks are listed as outreach targets `[needs a backlink export]`

## 8. Local SEO

Doctrine: `local-seo.md`.

- [ ] Google Business Profile is claimed, verified and complete: primary category, services, hours (including holidays), photos, description, website link
- [ ] Name, address and phone are identical on the site, in the `LocalBusiness` markup, on the Google Business Profile and on the main listings
- [ ] Listings exist and are accurate on the platforms AI assistants draw on for local answers: Apple Business Connect, Bing Places, Yelp, Facebook, and the category's own directory *(Widely observed)*
- [ ] `LocalBusiness` markup with the most specific subtype, real address or `areaServed`, `geo`, `openingHoursSpecification` `[scan: schema-org]`
- [ ] Each location has its own page with its own address, hours, map, staff or photos, and unique copy
- [ ] Service and service-area pages describe real services in real places -- no doorway pages that swap a city name
- [ ] The primary service and place appear in the title and H1 of the pages meant to rank for them
- [ ] Reviews: a steady flow of recent ones, answered by the owner, never gated, bought or written by staff
- [ ] Phone numbers are `tel:` links; address and hours are text, not an image
- [ ] Local rankings are tracked from the customer's location (a grid), not from the office

## 9. E-commerce

### 9a. Crawl (Technical SEO)
- [ ] One URL per product; variants and tracking parameters canonicalise to it
- [ ] Category pagination and filters follow §1 "Larger sites"
- [ ] Out-of-stock products keep their URL and say so; permanently discontinued ones redirect to the closest product or category
- [ ] Internal site-search result pages are noindexed and disallowed

### 9b. Product data (Structured Data)
- [ ] `Product` with `Offer` -- price, currency, availability -- matching the page and the merchant feed
- [ ] Shipping and return details are marked up
- [ ] Real identifiers (GTIN, SKU, brand); ratings only from reviews shown on the page
- [ ] The Merchant Center feed is healthy and matches the site

### 9c. Pages (On-Page)
- [ ] Category pages carry unique introductory copy and descriptive headings
- [ ] Product descriptions are the shop's own, not the manufacturer's text every reseller uses
- [ ] Product images are sharp, multiple, with descriptive alt text

## 10. International

- [ ] Each language or country version has its own URL (subdirectory, subdomain or ccTLD) -- not cookie- or IP-switched content on one URL
- [ ] `hreflang` uses valid codes, absolute URLs, a self-reference, return links and `x-default` `[scan: hreflang]`
- [ ] Each version's canonical points at itself, not at the default language
- [ ] Visitors are not force-redirected by IP or `Accept-Language` in a way that keeps crawlers out of the other versions
- [ ] Each version is in the sitemap
- [ ] Translations are real translations, including titles, descriptions and alt text

## 11. User-generated & dynamic content

- [ ] UGC pages carry enough unique text to justify indexing; thin ones are noindexed
- [ ] Links in user content carry `rel="ugc"` (or `nofollow`)
- [ ] A deleted or private item returns 404/410, not 200 with an error message `[scan: not-found]`
- [ ] Spam is moderated before it is indexable
- [ ] Public UGC pages are in the sitemap with real `lastmod` dates

## 12. Site migrations

A botched migration is the most common cause of sudden traffic loss.

- [ ] Every old URL is inventoried before launch (crawl + Search Console + analytics + backlink export)
- [ ] A 1:1 redirect map sends each old URL to its closest new equivalent in one 301/308 hop
- [ ] Top pages by traffic and by backlinks are checked by hand after launch
- [ ] Canonicals, hreflang, internal links, structured data and the sitemap use the new URLs
- [ ] The new site carries no leftover `noindex` or `Disallow: /` from staging
- [ ] The old sitemap stays submitted for a few weeks so crawlers find the redirects; Search Console "Change of Address" is filed for a domain move
- [ ] Rankings, clicks, the 404 report and crawl stats are watched weekly for at least eight weeks

## 13. Measurement readiness

- [ ] Google Search Console is verified (domain property) and someone reads it
- [ ] Bing Webmaster Tools is verified, the sitemap submitted, IndexNow enabled
- [ ] Analytics is installed, counts conversions, and separates AI-assistant referrals (`chatgpt.com`, `perplexity.ai`, `copilot.microsoft.com`, `gemini.google.com`, `claude.ai`)
- [ ] The Search Console generative-AI report and Bing's AI Performance report are being read (`geo-optimization.md` §12)
- [ ] A fixed prompt set with a recorded baseline exists (`aeo-measurement-template.md`)
- [ ] A baseline was captured **before** the fixes ship (`seo-scan.py score --save`, plus the metrics above)

## 14. Deliverable quality gates

- [ ] The report follows `audit-report-template.md`
- [ ] Every finding cites evidence -- a file and line, a URL and observed value, or a data file and date range
- [ ] Every recommendation carries a confidence tier
- [ ] Every finding has impact, effort, an owner and an ETA
- [ ] Measured scores (the scanner) are labelled as measured; judged scores as judged
- [ ] Anything that could not be fetched, read or measured is under "Could Not Verify"

## Scores

- **Technical score** -- `seo-scan.py score`, out of 10, from deterministic checks. It
  says which evidence produced it. This is the number to track before and after.
- **Department scores** -- each department's /10 judgement of its own area, with a
  one-line reason. They rank attention; they are not measurements.

| Score | Meaning |
|---|---|
| 9-10 | No structural issues; remaining work is content and authority |
| 7-8 | Sound foundation with specific fixes outstanding |
| 5-6 | Significant gaps that are holding the site back |
| 3-4 | Major technical or content problems |
| 1-2 | The site is hidden from search or from AI crawlers |
