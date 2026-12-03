# CMS SEO Implementation (WordPress / Shopify / Site Builders)

Most agency clients are not on Next.js. Read this when the target site runs
WordPress, Shopify, or a hosted site builder (Webflow, Squarespace, Wix). The
audit checklist and GEO playbook apply unchanged -- this file covers *how to
implement* fixes on each platform and the platform-specific traps to check.

## 1. WordPress

### Baseline Setup
- **One SEO plugin** -- Yoast SEO or Rank Math. Never both (duplicate meta tags,
  conflicting sitemaps). The plugin handles titles, meta descriptions,
  canonicals, OG/Twitter tags, and XML sitemaps.
- WordPress 5.5+ ships a native sitemap (`/wp-sitemap.xml`); SEO plugins replace
  it with their own (`/sitemap_index.xml` for Yoast). Confirm only ONE sitemap
  is live and that it's the one referenced in robots.txt.
- **robots.txt is virtual** by default. Edit it via the SEO plugin's file editor
  or place a physical `robots.txt` in the web root (physical overrides virtual).
  No AI-specific rules are needed: the default `User-agent: *` group already admits
  AI crawlers. If the file names individual crawlers, check that each named group
  repeats the `Disallow` lines -- a named group replaces `*` for that crawler
  (`geo-optimization.md` §6).
- **Settings -> Reading -> "Discourage search engines from indexing this site"**
  must be off in production. It is the classic leftover from staging and noindexes
  the whole site.
- **llms.txt** is optional and has no measured effect on search or AI visibility
  (`geo-optimization.md` §9). Several SEO plugins now generate one; leave it if
  it exists, do not sell it as a fix.

### WordPress-Specific Audit Traps
- **Thin archive pages** -- tag, date, and author archives generate hundreds of
  near-empty indexable pages. Noindex them in the SEO plugin unless they have
  real content.
- **Attachment pages** -- old WP versions created an indexable page per uploaded
  image. WP 6.4+ disables this by default; on older sites, enable the SEO
  plugin's "redirect attachment URLs to the file" option.
- **`?replytocom=` and other parameter URLs** -- check GSC for parameter-based
  duplicates; canonicals usually handle it, verify they do.
- **Page builder bloat** (Elementor/Divi) -- deep div nesting and heavy CSS/JS
  wreck LCP/INP. Audit with PageSpeed; caching plugin (WP Rocket or equivalent)
  + image optimization (WebP conversion) are the standard first moves.
- **Schema**: SEO plugins output basic Organization/Article/BreadcrumbList
  JSON-LD automatically. For anything beyond that (LocalBusiness, Product), add
  custom JSON-LD via the theme (`wp_head` hook) or a snippets plugin -- and confirm
  the plugin's auto-schema doesn't duplicate the same `@type`. FAQ and HowTo blocks
  still emit markup, but Google shows no rich result for either
  (`schema-templates.md` §1).
- **Robots meta defaults**: check the SEO plugin's site-wide robots settings for
  `nosnippet`, `max-snippet`, `noarchive` or `noimageindex`. One checkbox there
  removes every page from snippets and AI answers (`snippet-eligible`).
- **Security and caching plugins, and the host's own firewall**, can refuse AI
  crawlers that robots.txt allows. `seo-probe.py bots <url>` shows it; the fix is in
  the plugin's or CDN's bot settings.
- **Category-in-URL settings** -- changing permalink structure on an established
  site without a redirect map is a self-inflicted migration. Flag any permalink
  change as Critical-risk (see Site Migrations section of the audit checklist).

### High-Value WordPress Wins
1. Fix titles/descriptions sitewide via the SEO plugin's templates (`%%title%% %%sep%% %%sitename%%`)
2. Noindex thin archives; consolidate near-duplicate tag pages
3. Caching + WebP -- usually the biggest single CWV improvement
4. LocalBusiness JSON-LD for local clients (see `schema-templates.md`)
5. Named author pages with real bios for E-E-A-T (map to `Person` schema)

## 2. Shopify

### What Shopify Handles Automatically
- Sitemap at `/sitemap.xml` (auto-generated, not editable) -- submit to GSC/Bing
- Canonical tags in standard themes (collection-scoped product URLs
  canonicalize to `/products/handle`)
- SSL, and `robots.txt` with sensible defaults

### What You Can and Should Edit
- **robots.txt** -- editable since 2021 via `robots.txt.liquid`
  (Online Store > Themes > Edit code > Add template > robots). Extend
  `{{ robots.default_groups }}`; never replace it or remove Shopify's default
  checkout/cart disallows. No AI-specific rules are needed. If you add a group for a
  named crawler, repeat the default disallows in it.
- **Titles/meta** -- per-product/collection/page in the admin ("Search engine
  listing"); theme-level defaults in `theme.liquid`.
- **Structured data** -- standard themes emit basic Product JSON-LD. Verify it
  includes `offers` with real price/availability; extend via a theme snippet
  rendered in `theme.liquid` rather than stacking multiple SEO apps that each
  inject their own (duplicate Product schema is a common Shopify failure). The
  full product template, with shipping and returns: `schema-templates.md` §8.
- **Merchant listings** -- price and availability in the markup, on the page and in
  the Google & YouTube channel feed must agree, or listings are disapproved.
- **llms.txt** -- root files are not user-editable on Shopify. Whatever the platform
  serves at `/llms.txt`, it is optional and has no measured effect
  (`geo-optimization.md` §9): report what `seo-probe.py` finds, nothing more.

### Shopify-Specific Audit Traps
- **Duplicate product URLs** -- internal links must use the canonical
  `/products/handle` form, not `/collections/x/products/handle`. Standard themes
  link the collection-scoped form by default (`within: collection`); check the
  theme's product-card snippet.
- **Variant parameter URLs** (`?variant=123`) -- canonicals handle indexing, but
  ad/social links spread them; fine to leave, just don't sitemap them.
- **Thin collection pages** -- collections with no description text are
  boilerplate-only pages at scale. Add 100-200 words of real category content
  (this doubles as prime GEO extraction material).
- **App bloat** -- every app injects JS; measure PageSpeed before/after app
  installs. Remove leftovers from uninstalled apps in `theme.liquid`.
- **Blog limitations** -- Shopify's blog lacks native author profiles.
  For content-led GEO strategies, consider hosting the blog on a subdomain
  or headless setup only if the client has real publishing volume; otherwise
  work within Shopify and add `Person` author JSON-LD manually.

## 3. Site Builders (Webflow / Squarespace / Wix)

All three now expose the essentials -- per-page titles/descriptions, automatic
sitemaps, editable robots.txt (Webflow/Squarespace; Wix via SEO settings), and
custom code injection for JSON-LD.

Builders also own the hosting, so **they decide which crawlers get in**. Several have
a setting that blocks AI crawlers for the whole site; it is easy to switch on without
realising what it costs. Check the builder's crawler / AI settings, and measure with
`seo-probe.py robots <origin>` and `seo-probe.py bots <url>`. [Verify the setting's
current name in the builder's own UI at audit time.]

- **Webflow**: best of the three for SEO control. Per-page OG fields, per-page
  custom code (head) for JSON-LD, editable robots.txt, auto sitemap. CMS
  collection templates let you bind JSON-LD fields dynamically.
- **Squarespace**: solid defaults; JSON-LD via per-page code injection
  (Settings > Advanced > Code Injection on Business plan+).
- **Wix**: has SEO settings panels and structured data support per page; verify
  output with Rich Results Test rather than trusting the UI.

For all builders: the ceiling is lower than WordPress/frameworks -- if the
audit calls for programmatic pages, hreflang at scale, or edge redirects, note
the platform limit explicitly in the report rather than promising workarounds.

## 4. Cross-Platform Verification (Any CMS)

After implementing on any platform, verify from outside the CMS -- the admin UI
lies by omission:

```bash
python3 <SCAN> score https://client-site.com --save      # before
#   ... the client applies the changes ...
python3 <SCAN> score https://client-site.com --compare   # after: every worked check should pass
python3 <PROBE> bots https://client-site.com/            # are crawlers treated alike at the edge?
```

The scorecard is the acceptance test: platform makes no difference to the criteria.
For a URL-only engagement the changes are delivered as a fix pack
(`fix-playbook.md`, *Live site, no code access*).
