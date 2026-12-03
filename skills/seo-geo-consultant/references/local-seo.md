# Local SEO

For businesses that serve customers at a place or within an area: restaurants,
clinics, trades, shops, agencies, multi-location brands. Read this when the site has
a street address, a service area, location pages, or the goal mentions "near me",
the map pack or a city.

Study figures are dated **December 2026** and come from vendor research: quote them
as directional, with the source named.

## 1. How local results are chosen

- **Google's local pack and Maps** rank on relevance (does the listing match the
  search), distance (how far the business is from the searcher or the named place)
  and prominence (how well known it is: reviews, links, mentions).
  [Standards-based -- Google Business Profile documentation.] Distance cannot be
  optimised; relevance and prominence can.
- **The listing, not the website, is the primary document.** A local pack result is a
  Google Business Profile. The site supports it: it confirms the facts, earns the
  links and carries the pages that rank in the ordinary results underneath.
- **AI answers draw on listings too.** Google's AI surfaces lean on the Business
  Profile; ChatGPT's local answers most often cite Yelp, with Apple's business
  listing also prominent; assistants not grounded in a maps product get business
  details wrong far more often. [Widely observed -- vendor studies, 2026: one found
  Yelp as a source in about 80% of ChatGPT's local answers; another measured business
  details about 68% accurate on ChatGPT and Perplexity against near-complete accuracy
  on Google's maps-grounded assistant.]

What follows: accurate, complete, consistent listings across several platforms --
not only Google -- are now part of being findable.

## 2. Two evidence modes

**A. With access or data** -- the owner shares Business Profile performance data, a
local-rank or citation export, or the orchestrator pulls it through a local-SEO data
connector (`owned-data-guide.md` §5). Findings are *data-backed*.

**B. Outside view only** -- what a search shows, plus the site itself. The Business
Profile dashboard, its insights and its edit history are invisible; say so, and put
the access request in Data Requests. Never describe a profile you did not see.

## 3. The audit

### 3.1 The business facts
Establish one canonical record before checking anything else -- and get it from the
client, not from whichever listing ranks first:

- Exact business name (as on the signage: no keywords or city added)
- Address, or the fact that it is a service-area business with no public address
- Primary phone number
- Opening hours, including public holidays
- Primary category and the services offered
- Website URL

Everything below is compared against this record. A missing fact is `input` for the
fix run -- never inferred.

### 3.2 Google Business Profile
- Claimed and verified by the business (not a former agency).
- **Primary category** is the most specific accurate one; secondary categories only
  for services really offered.
- Name matches the record. Extra keywords in the name are a guideline violation that
  competitors report.
- Hours, services, attributes, description and website link are filled in and current.
- Recent photos of the premises, the team and the work.
- The website link carries tracking parameters so listing clicks are visible in
  analytics.
- Multi-location: one profile per location, each linking to its own location page.
- Service-area business: the address is hidden and the service area set, rather than
  a virtual office address.

### 3.3 Consistency across listings (NAP)
Name, address and phone identical -- character for character where it matters -- on:

- the site (footer, contact page, location pages) and its `LocalBusiness` markup
- Google Business Profile
- Apple Business Connect and Bing Places
- Yelp, Facebook, and the category's own directory (the booking, travel, legal,
  medical or trade platform customers actually use)
- the data aggregators that feed smaller directories in the client's country

Report duplicates, old addresses, old phone numbers and closed locations still
listed. Mode B finds these by searching the name, the phone number and the address.

### 3.4 The site
- **A location page per location** with that location's own address, hours, phone,
  embedded map or directions, photos, staff or service detail, and copy that is not
  a template with the city swapped.
- **Service pages** for the main services; **service-area pages** only where there is
  something specific to say about serving that place. A hundred near-identical
  "[service] in [town]" pages are doorway pages -- a spam-policy violation.
- The primary service and place in the title and H1 of the page meant to rank.
- NAP as text (not an image), phone as a `tel:` link, hours in a table.
- `LocalBusiness` markup with the most specific subtype, on the homepage for a single
  location or on each location page (`schema-templates.md` §9). Checked by
  `schema-org`; the facts in it are checked by you against §3.1.
- Fast on a phone: local searches are mostly mobile (`audit-checklist.md` §5).
- Everything else in the technical and on-page checklists applies unchanged.

### 3.5 Reviews
- Volume, average and **recency** on Google and on the category's key platform.
- The owner replies -- to praise briefly, to criticism specifically and calmly.
- A standing way of asking every customer (a card, a follow-up message, a QR code).
- Never: review gating (asking only happy customers), incentives without disclosure,
  staff or family reviews, buying reviews. These break platform policy and
  consumer-protection law, and platforms remove reviews in bulk when they find them.
- Stars shown on the site must be real and attributed. `aggregateRating` on the
  business's own `LocalBusiness` markup earns no stars in Google.

### 3.6 Local prominence
- Links and mentions from the area: local press, chambers and trade bodies,
  suppliers, sponsorships, community pages (`authority-offsite.md`).
- Presence on the "best [service] in [city]" pages that rank.

### 3.7 Tracking
- Local rankings measured **from the customer's location**: a rank grid across the
  service area, not one search from the office. The pack changes street by street.
- Business Profile performance: calls, direction requests, website clicks, the
  searches that showed the listing.
- Calls and bookings from the site counted as conversions.
- For AI answers: the prompts customers would ask ("best [service] near [area]",
  "[business] opening hours"), run per assistant, noting whether the business
  appears and whether the details are right (`aeo-measurement-template.md`).

## 4. Who fixes what

| Fix | Where | Who |
|---|---|---|
| `LocalBusiness` JSON-LD, NAP block, `tel:` links, hours table, location-page template | The codebase | `/seo-fix` / the fix engineer, **once the facts in §3.1 are supplied** |
| Titles, H1s and copy for location and service pages | The codebase / CMS | Fix engineer for structure; the client for facts and photos |
| Business Profile categories, hours, photos, services | Google's dashboard | The client or their agency -- not automatable from here |
| Other listings and duplicates | Each platform, or a listings service | The client or their agency |
| Reviews | Operations | The client |

The fix engineer never invents an address, a phone number, hours, a category or a
rating to complete a template. Missing fact -> the property is omitted and the fact
is listed as needed.

## 5. Multi-location and special cases

- **Multi-location:** a store locator that links to crawlable location pages (not a
  JavaScript-only map), one profile and one `LocalBusiness` block per location, each
  with its own `@id`, all referencing the parent organisation.
- **Service-area businesses:** no street address published; `areaServed` in markup;
  pages for the areas genuinely served.
- **Practitioners** (doctors, lawyers, agents) may have their own profiles beside the
  practice's: keep names and categories distinct so they do not compete.
- **Moves and rebrands:** update the Business Profile first, then the site, then the
  other listings, and keep the old phone number forwarding while they catch up.

## 6. Data requests worth making

| Export or access | What it settles |
|---|---|
| Business Profile performance export (or manager access) | Calls, directions, clicks, search terms, which profile is live |
| Local rank grid for the main services | Where in the service area the business actually appears |
| Citation / listings audit | NAP consistency at scale, duplicates |
| Review export across platforms | Volume, recency, response rate, themes |
| AI-visibility report for local prompts | Whether assistants name the business and get it right |
