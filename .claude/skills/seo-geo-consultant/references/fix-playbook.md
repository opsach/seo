# Fix Playbook

How to fix every check `seo-scan.py` reports, per stack, and how to prove the fix
worked. `/seo-fix` and the `seo-fix-engineer` agent work from this file; each
section's anchor is the scanner's check ID (`fix-playbook.md#canonical`).

The scanner decides **what** is broken and **where**. This file decides **how**.
The rendered output decides **whether it worked**.

---

## Rules that apply to every fix

1. **Confirm before editing.** Read the file the scanner points at and confirm the
   finding still holds. The source scan is heuristic; rendered evidence is not.
2. **Fix at the source, never in build output.** Edit `app/layout.tsx`, the Astro
   layout, the Hugo partial -- never `dist/`, `out/`, `.next/`, `_site/`, `public/`
   of a Hugo/Gatsby build. Static-HTML sites are the exception: there the HTML *is*
   the source.
3. **One source of truth per value.** Put the site URL, brand name and default
   image in one place (framework config, or a small `site` config module) and
   reference it. Scattering the domain across 30 files is how canonicals rot.
4. **Never invent facts.** Titles, descriptions and alt text are *derived from the
   page's own content* -- that is writing, and it is in scope. Phone numbers,
   addresses, prices, ratings, review counts, author credentials, founding dates,
   social profiles and logos are *facts*: use them only when they are in the
   codebase or the user supplied them. Missing fact -> omit the property, list it
   in the report.
5. **Match the codebase.** Same component patterns, quoting, formatting and file
   layout as the neighbouring code. Run the project's formatter if it has one.
6. **Preserve appearance.** SEO fixes should not change how the page looks. When
   demoting an `<h1>` to `<h2>`, keep its classes (and add one if CSS targets the
   tag). When adding image dimensions, keep `height: auto` responsive behaviour.
7. **Verify with the scanner, not by eye.** Rebuild, re-score with `--compare`,
   and read the diff. A check that did not move was not fixed.

## Fix classes

| Class | Meaning | `/seo-fix` behaviour |
|---|---|---|
| `auto` | Derived from the site itself; no business decision | Fixed without asking |
| `input` | Needs a fact (site URL, brand, image) | Fixed once the fact is known; asked **once**, all together |
| `review` | Changes behaviour, or is a business decision | Listed with its consequence; fixed only when approved |

The scanner can override a check's class for one project -- e.g. on a client-rendered
SPA, unique titles need prerendering, so `title-unique` becomes `review`.

**Advisory checks** (weight 0, listed under *Optional* in the scorecard) cover
practices that are Experimental under `evidence-policy.md`. They never lower the
score. `/seo-fix` applies one only when it is named in `approve=`; today that is
`llms-txt`.

## Facts

| Fact | Used by | Where to look first | If missing |
|---|---|---|---|
| `site_url` | base-url, canonical, sitemap-present, robots-sitemap, hreflang, og-image, schema-org, llms-txt | `seo-scan.py detect` (config, CNAME, `.env*`, existing canonicals) | Ask. Never use a Vercel/Netlify preview URL unless the user confirms it is production |
| `brand` | title template, og:site_name, schema-org, llms-txt | detect (siteName, title template, manifest, config title) | Ask |
| `lang` | html-lang | detect; otherwise the language the copy is written in | Infer from the copy (that is observation, not invention) |
| `og_image` | og-image | detect (`og*.png`, `opengraph-image.*`) | Next.js: generate one (see [og-image](#og-image)); elsewhere ask |
| `icon` | favicon | detect (`favicon.*`, `icon.*`) | Ask; do not draw a logo |
| `logo` | schema-org `logo` | detect (`logo.*`) | Omit the property |
| `same_as` | schema-org `sameAs` | detect (social links already on the site) | Omit the property |

## Order of operations

Dependencies decide the order; the fix plan is sorted to respect them.

1. `server-rendered` first when it fails -- on a client-rendered SPA every other
   page-level fix is invisible to crawlers until content is in the HTML.
2. `base-url` before `canonical`, `og-image`, `sitemap-present`, `robots-sitemap`,
   `schema-org` -- they all resolve against it.
3. `schema-valid` before `schema-org` -- a broken block may already contain the entity.
4. `meta-in-head` before any per-page metadata work -- it decides whether crawlers
   see that metadata at all.
5. Site files (`robots-*`, `sitemap-present`, `sitemap-lastmod`) are independent --
   do them together. `sitemap-urls` and `links-internal` after the pages they point
   at are final (a fixed redirect or a removed page changes both).
6. Page metadata (`title*`, `description*`, `hreflang`, `og-tags`, `twitter-card`) --
   root defaults first, then per-page values.
7. Content hygiene (`h1`, `img-alt`, `img-dimensions`, `font-display`) last.

## Getting rendered evidence

`seo-scan.py detect` prints the exact commands for the project. The patterns:

| Stack | Build | Score |
|---|---|---|
| Next.js (server) | `npm run build` | `score . --serve "npx next start -p 4319" --url http://localhost:4319` |
| Next.js (`output: 'export'`) | `npm run build` | `score . --html out` |
| Vite / CRA | `npm run build` | `score . --html dist` (CRA: `build`) |
| Astro (static) | `npm run build` | `score . --html dist` |
| Gatsby / Hugo | build | `score . --html public` |
| Jekyll / Eleventy | build | `score . --html _site` |
| SvelteKit / Remix / SSR | `npm run build` | `score . --serve "<start cmd>" --url http://localhost:4319` |
| Static HTML | none | `score .` |
| No code (live site) | none | `score https://yourclient.com` |

`--serve` starts the server, waits for it, scans and **always stops it** -- never leave
a background server running between tool calls. Pick a free port; if the scanner
says the port already answers, another server is on it (exit 7).

If dependencies are not installed and cannot be (no network, no lockfile), score
from source alone and say so: source-only results are heuristic.

---

## Crawl & index

### robots-present <a name="robots-present"></a>

`/robots.txt` must exist. Absent is not fatal (crawling is unrestricted by default)
but it leaves no sitemap pointer and no explicit AI-crawler policy.
[Confidence: Standards-based]

Content (merge with any existing rules -- never drop an existing `Disallow` without approval):

```
User-agent: *
Allow: /
Disallow: /api/        # only paths that exist and should stay private

Sitemap: <site_url>/sitemap.xml
```

That is complete. The `*` group admits every search and AI crawler, so **do not add
a per-crawler "Allow" group**: a named group *replaces* the `*` group for that
crawler, and one that says only `Allow: /` silently opens the private paths to it
(see [robots-groups](#robots-groups)). Add a named group only when the existing file
already treats a crawler differently -- and then repeat every `Disallow` in it.
Training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot) are a licensing
decision: leave whatever the site already does, and never add blocks for them unasked.

| Stack | Where |
|---|---|
| Next.js App Router | `app/robots.ts` returning `MetadataRoute.Robots` (see `nextjs-implementation.md` §4) -- or `public/robots.txt` if the project already uses static files |
| Next.js Pages, Vite, CRA, Astro, Nuxt, Remix | `public/robots.txt` |
| SvelteKit, Gatsby, Docusaurus, Hugo | `static/robots.txt` (Hugo alternative: `enableRobotsTXT = true` + `layouts/robots.txt`) |
| Jekyll, Eleventy, static HTML | `robots.txt` at the site root (Eleventy: add a passthrough copy) |
| WordPress | SEO plugin's robots editor, or a physical `robots.txt` in the web root |
| Shopify | `templates/robots.txt.liquid` -- extend `{{ robots.default_groups }}`, do not replace it |

**Verify:** rendered `robots-present`, `robots-syntax`, `ai-crawlers` pass.

### robots-search-open <a name="robots-search-open"></a> -- review

Googlebot or Bingbot is blocked at `/`. Usually a staging `Disallow: /` that shipped
to production; occasionally deliberate (an app behind login). **Ask before changing.**
State the consequence plainly: while it stands, the site cannot rank at all.
Fix by removing the blanket `Disallow: /` for `*` (or the named bot) and keeping
only the private paths. If the file is generated per environment, fix the
environment switch, not the output.

### robots-syntax <a name="robots-syntax"></a>

Unknown directives and rules before any `User-agent` are ignored by crawlers --
the author's intent silently does nothing. Fix each reported line: typo'd field
names (`Dissallow`), rules above the first `User-agent`, missing colons.

### robots-groups <a name="robots-groups"></a> -- review

A crawler that has its own `User-agent` group obeys **only** that group; the `*`
rules do not apply to it. [Confidence: Standards-based -- RFC 9309 §2.2.1.] The
scanner lists each named crawler and the `*` Disallow rules it no longer honours:

```
User-agent: *
Disallow: /admin/
Disallow: /cart/

User-agent: Googlebot      # Googlebot may now crawl /admin/ and /cart/
Allow: /
```

Fix, in order of preference:

1. **Delete the named group** when it only repeats what `*` already grants
   (`Allow: /`). The crawler falls back to `*` and inherits everything.
2. **Repeat the rules** when the group must stay (it sets something `*` does not):
   copy every missing `Disallow` into it. Consecutive `User-agent` lines share one
   group, so several crawlers can share one block.

It is `review` because the difference may be deliberate -- a site that blocks `/api/`
for everyone but lets Googlebot fetch it so pages render. Ask, state what becomes
blocked, then change it. Next.js `app/robots.ts`: `userAgent` takes an array and
`disallow` the shared list (`nextjs-implementation.md` §7).

**Verify:** `robots-groups` passes; `seo-probe.py robots <origin>` no longer prints
"Rules that named groups do NOT inherit".

### robots-sitemap <a name="robots-sitemap"></a> -- input: site_url

Add `Sitemap: <site_url>/sitemap.xml` -- an **absolute** URL; relative values are
invalid. In `app/robots.ts`: `sitemap: \`${SITE_URL}/sitemap.xml\``.

### sitemap-present <a name="sitemap-present"></a> -- input: site_url

| Stack | Fix |
|---|---|
| Next.js App Router | `app/sitemap.ts` listing every public route; dynamic routes from the same data source the pages use (`nextjs-implementation.md` §3) |
| Next.js Pages | `next-sitemap` (postbuild) or `pages/sitemap.xml.ts` with `getServerSideProps` writing XML |
| Astro | `@astrojs/sitemap` integration (needs `site` in `astro.config`) |
| Nuxt | `@nuxtjs/sitemap` module (needs site url) |
| SvelteKit | `src/routes/sitemap.xml/+server.ts` returning XML with `content-type: application/xml` |
| Gatsby | `gatsby-plugin-sitemap` (needs `siteMetadata.siteUrl`) |
| Hugo | built in -- confirm `sitemap` is not in `disableKinds` |
| Jekyll | `jekyll-sitemap` plugin |
| Eleventy | a `sitemap.njk` template with `permalink: /sitemap.xml` over `collections.all` |
| Vite / CRA | generate `public/sitemap.xml` in a build script from the route list -- do not hand-maintain it |
| Static HTML | write `sitemap.xml` listing every page file's URL |
| WordPress / Shopify | built in (`/wp-sitemap.xml` or the SEO plugin's; Shopify `/sitemap.xml`) -- just reference it |

Exclude noindex pages, redirects, 404s and parameter URLs. **Verify:** the
rendered sitemap lists production URLs (`sitemap-present` fails on localhost or
placeholder hosts).

### sitemap-lastmod <a name="sitemap-lastmod"></a>

`lastModified: new Date()` stamps every URL with the build time; crawlers learn to
ignore lastmod that is not trustworthy. [Confidence: Standards-based -- Google
documents that it uses lastmod only when it is consistently accurate.]
Use a real change date (content front matter `updated`/`date`, CMS `updatedAt`,
or `git log -1 --format=%cI -- <file>` at build time). If no honest date exists,
**omit** lastmod rather than fake it -- the scanner passes an absent lastmod and
warns only on dates that are all identical.

### sitemap-urls <a name="sitemap-urls"></a>

A sitemap is the list of URLs you want indexed. The scanner fetches the listed URLs
it can reach and fails any that redirect, return 404/410/5xx, are `noindex`, declare
a different canonical, or sit on another host. It warns when an indexable page it
crawled is missing from the sitemap. [Confidence: Standards-based -- Google's
sitemap guidelines.]

- **Redirects / 404s:** the generator is reading a stale list. Build the sitemap from
  the same source the routes come from (the CMS query, the content collection, the
  route table) so a removed or moved page leaves it automatically.
- **noindex / non-canonical entries:** filter them where the list is built
  (`posts.filter((p) => !p.noindex)`); with a plugin, use its exclude option
  (`@astrojs/sitemap` `filter`, `next-sitemap` `exclude`, Yoast/Rank Math per-page
  "exclude from sitemap").
- **Another host:** remove the entry. Cross-host entries are ignored.
- **Missing pages:** add them, or -- if they should not be indexed -- mark them
  `noindex` and leave them out.
- Static HTML: edit `sitemap.xml` by hand to match the files.

**Verify:** `sitemap-urls` passes. On a large site also compare against a full crawl
export (`owned-data-guide.md`): the scanner checks only the URLs it fetched.

### host-canonical <a name="host-canonical"></a> -- review

Measured on a live origin only: `http://` and `https://`, with and without `www`,
must all end at **one** https URL. The scanner fails split origins (two variants that
both answer 200) and HTTP served without a redirect, and warns on chains of three or
more hops or a variant that does not resolve. [Confidence: Standards-based.]

This is hosting configuration, rarely in the repository:

| Where | Fix |
|---|---|
| Vercel / Netlify / Cloudflare Pages | Add both hostnames to the project and mark one primary: the platform issues a single 308 from the other. HTTPS redirect is on by default |
| Cloudflare (proxy) | "Always Use HTTPS" on; one Redirect Rule `www` -> apex (or the reverse), status 301 |
| nginx | One `server` block per non-canonical variant: `return 301 https://yourdomain.com$request_uri;` |
| Apache | One `RewriteRule ^ https://yourdomain.com%{REQUEST_URI} [L,R=301]` behind host/HTTPS conditions |
| Next.js `redirects()` | Only for path redirects; host redirects belong to the platform |
| WordPress | Settings -> General: both URLs on the canonical host; then the server rule above |

Point every variant **straight** at the final URL -- `http://www` -> `https://www`
-> `https://apex` -> `/en` is three hops where one would do. A `www` that does not
resolve needs a DNS record plus the redirect.

It is `review` because it changes production routing: confirm which host is
canonical (the one in the canonical tags and the sitemap) before touching it.

**Verify:** `seo-probe.py redirects <domain>` shows four variants converging;
`host-canonical` passes on the next live score.

### not-found <a name="not-found"></a>

Unknown URLs must answer HTTP 404 (or 410), not 200 with a "not found" page. The
scanner probes three paths, because they fail independently: an unknown top-level
URL, an unknown item inside each section (`/blog/<missing>`), and an unknown file
(`/<missing>.html`).

| Stack | Fix |
|---|---|
| Next.js | returns 404 by default; add `app/not-found.tsx` only for branding |
| Next.js, a dynamic route that answers **200 + noindex** for a missing item | a `loading.tsx` (or a Suspense boundary above the lookup) started the response before `notFound()` ran. Look the item up before any Suspense boundary: delete the segment's `loading` file and wrap only the slow part in `<Suspense>` inside the page (`nextjs-implementation.md` §4). Or prebuild the params and set `dynamicParams = false` |
| Next.js, a root `[locale]` segment that answers 200 for `/robots.txt` or `/x.html` | `export const dynamicParams = false` beside `generateStaticParams` in `app/[locale]/layout.tsx` (`nextjs-implementation.md` §10) |
| Astro / Gatsby / Nuxt / SvelteKit | `src/pages/404.astro` · `src/pages/404.js` · `error.vue` · `src/routes/+error.svelte` |
| Hugo / Jekyll / static | `404.html` at the output root (most static hosts serve it with status 404) |
| Vite / CRA SPA | host config -- review: Netlify `/* /index.html 200` rewrites everything to 200; prerender known routes and configure the host to 404 unknown ones |

### noindex-sitewide <a name="noindex-sitewide"></a> -- review

A root-level `noindex` (Next.js root `robots: { index: false }`, a layout `<meta
name="robots" content="noindex">`, an `X-Robots-Tag` header, WordPress "Discourage
search engines") removes every page from search. Confirm with the user whether the
site is meant to be public; if yes, remove it at the root and keep `noindex` only
on the pages that need it (admin, search results, thank-you pages).

---

## Metadata

### base-url <a name="base-url"></a> -- input: site_url

| Stack | Setting |
|---|---|
| Next.js App Router | `metadataBase: new URL(SITE_URL)` in the root layout's `metadata` |
| Astro | `site: 'https://…'` in `astro.config.*` |
| Nuxt | `site: { url }` (Nuxt SEO) or `runtimeConfig.public.siteUrl` |
| Gatsby | `siteMetadata.siteUrl` |
| Docusaurus | `url` |
| Hugo | `baseURL = 'https://…/'` |
| Jekyll | `url: "https://…"` in `_config.yml` |
| Everything else | one exported `SITE_URL` constant (e.g. `src/lib/site.ts`), read from an env var when the project already uses env config |

Never hardcode `localhost`, a preview URL or a placeholder.

### title <a name="title"></a>

Every indexable page needs a unique, descriptive `<title>`: primary topic first,
brand last, 50-60 characters as a target (the scanner flags outside 15-65).
**Write it from the page's own H1 and copy** -- no claims the page does not make.
Check the length before writing it: `python3 <SCAN> len "Candidate title" "Candidate description"`.
Homepage: `Brand -- what it is / for whom`. Starter titles (`Create Next App`,
`Vite + React`, `Home`) always fail.

| Stack | Pattern |
|---|---|
| Next.js App Router | root: `title: { default: 'Brand -- value prop', template: '%s \| Brand' }`; each page: `export const metadata = { title: 'Page topic' }`; dynamic routes: `generateMetadata` |
| Next.js, `'use client'` page | a client component cannot export metadata: add a `layout.tsx` beside it that exports `metadata`, or move the client part into a child component |
| Next.js Pages | `<Head><title>…</title></Head>` per page, or next-seo `<NextSeo title>` |
| Vite / CRA | default in `index.html`; per route with `react-helmet-async` -- visible to crawlers only with prerendering ([server-rendered](#server-rendered)) |
| Astro | pass `title` to the layout; layout renders `<title>{title} \| {BRAND}</title>` |
| Nuxt | `useSeoMeta({ title })` per page; `titleTemplate` in `app.head` or `useHead` |
| SvelteKit | `<svelte:head><title>…</title></svelte:head>` per route |
| Gatsby | `export const Head = () => <title>…</title>` per page |
| Hugo | head partial: `{{ if .IsHome }}{{ site.Title }}{{ else }}{{ .Title }} \| {{ site.Title }}{{ end }}` |
| Jekyll | `jekyll-seo-tag` (`{% seo %}`) + front-matter `title` |
| Eleventy | layout `<title>{{ title }} \| {{ site.name }}</title>` + front matter |
| Static HTML | edit `<title>` in each file |
| WordPress | theme `add_theme_support( 'title-tag' )`; titles via the SEO plugin's templates |
| Shopify | `layout/theme.liquid`: `<title>{{ page_title }}{% unless page_title contains shop.name %} -- {{ shop.name }}{% endunless %}</title>` |

### title-unique <a name="title-unique"></a>

The scanner lists pages that share a title (rendered) or routes that inherit the
root default (Next.js source). Give each its own title per [title](#title). On a
client-rendered SPA this is `review`: it needs prerendering, not just a head manager.

### description <a name="description"></a>

A 140-160 character summary of **what the page actually says**, with a reason to
click. Not a ranking factor, but it is the snippet people read. Same placement as
titles (`description` in Next.js metadata, `<meta name="description">` elsewhere,
`useSeoMeta({ description })`, front matter `description` for Hugo/Jekyll/Eleventy/
Astro content). Replace starter text (`Generated by create next app`).

### description-unique <a name="description-unique"></a>

As [title-unique](#title-unique), for descriptions.

### canonical <a name="canonical"></a> -- input: site_url

Every indexable page declares its own absolute URL. The scanner fails pages that
are missing one, point at a placeholder/local host, or -- the dangerous case --
several pages that all point at one URL.

| Stack | Pattern |
|---|---|
| Next.js App Router | root layout: `metadataBase` + `alternates: { canonical: './' }`. `'./'` resolves to each route's own URL (verified on Next.js 15.5 and 16.4). **Never `canonical: '/'` in the root layout** -- every page that does not override it inherits it and declares itself a duplicate of the homepage (verified, same build). Pages with query-driven variants override with an explicit path |
| Next.js Pages | in `_app` or a `Seo` component: `<link rel="canonical" href={SITE_URL + (router.asPath.split(/[?#]/)[0])} />` |
| Astro | layout: `<link rel="canonical" href={new URL(Astro.url.pathname, Astro.site)} />` |
| Nuxt | Nuxt SEO adds it; otherwise `useHead({ link: [{ rel: 'canonical', href: SITE_URL + route.path }] })` |
| SvelteKit | `+layout.svelte`: `<link rel="canonical" href={SITE_URL + page.url.pathname} />` (`page` from `$app/state`; `$page` from `$app/stores` before Svelte 5) |
| Gatsby | in `Head`: `siteUrl + location.pathname` |
| Hugo | `<link rel="canonical" href="{{ .Permalink }}">` |
| Jekyll | `{% seo %}`, or `<link rel="canonical" href="{{ page.url \| absolute_url }}">` |
| Eleventy | `<link rel="canonical" href="{{ site.url }}{{ page.url }}">` |
| Static HTML | one absolute `<link rel="canonical">` per file |
| Vite / CRA | per route via the head manager **plus** prerendering. Never a canonical in `index.html` for a multi-route SPA -- every route would canonicalize to the homepage |
| WordPress / Shopify | core/plugin and `{{ canonical_url }}` handle it; fix the settings, not the template |

Use the same host form everywhere (https, www or apex as production redirects to).
**One canonical per page:** two different canonical tags cancel each other -- the
usual cause is a layout and a plugin (or a page component) both emitting one. Remove
the template-level tag and keep the per-page one.

### meta-in-head <a name="meta-in-head"></a>

`<title>`, the meta description, `rel=canonical` and the robots meta must be inside
`<head>` in the HTML the server sends. The scanner fails pages where they exist only
in `<body>`, after re-fetching as each crawler that reads the HTML as sent (Bingbot,
GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot): a site that serves all of them
correctly passes, and the evidence names the ones it does not. [Confidence: Standards-based for the position -- HTML
defines these as head content and Google reads `rel=canonical` from the head only.
Experimental for how each AI crawler treats them in the body. See
`geo-optimization.md` §8.]

| Cause | Fix |
|---|---|
| **Next.js 15.2+ streaming metadata** -- `generateMetadata` on a dynamically rendered route | Set `htmlLimitedBots` in `next.config` to Next's default list plus the AI crawlers (the exact value: `nextjs-implementation.md` §3). No user-visible change, no business decision: `auto` |
| Same, simplest form | `htmlLimitedBots: /.*/` -- every client waits for the metadata. Use when the regex is unwelcome; mention the TTFB trade-off |
| Same, where the route can be static | `generateStaticParams` (and no request-time data): the metadata is built into `<head>` |
| A head manager that runs only in the browser (`react-helmet`, `useHead` without SSR) | Not this check: the tags are absent from the HTML entirely -- see [server-rendered](#server-rendered) |
| A template that prints `<title>`/`<meta>` inside `<body>` (a partial included in the wrong place) | Move the include into the head template |

**Verify:** rebuild, re-score with `--serve`; `seo-probe.py bots <url>` shows the
head tags in `<head>` for gptbot, oai-searchbot, claudebot and perplexity.

### hreflang <a name="hreflang"></a>

Scored only when a page carries `hreflang` links. Each language version must
[Confidence: Standards-based -- Google's localized-versions documentation]:

1. use a valid code -- ISO 639-1 language, optional ISO 3166-1 region, **hyphen**
   separated (`en`, `en-GB`, `pt-BR`; not `en_GB`, not `uk` for the United Kingdom);
2. use absolute URLs;
3. list **itself** as well as every other version;
4. be linked back by every version it lists (no return link = the pair is ignored);
5. include an `x-default` for visitors whose language has no version (warning only).

Generate the whole set from one list of locales in one place, so no version can
forget another:

| Stack | Pattern |
|---|---|
| Next.js | `alternates.languages` in `generateMetadata`, built from the locale list (`nextjs-implementation.md` §10) |
| Astro | a `<link rel="alternate" hreflang>` loop over the locales in the base layout, from `Astro.url.pathname` |
| Nuxt | `@nuxtjs/i18n` with `baseUrl` set emits them (`useLocaleHead`) |
| Hugo | `{{ range .AllTranslations }}<link rel="alternate" hreflang="{{ .Language.LanguageCode }}" href="{{ .Permalink }}">{{ end }}` |
| WordPress | the translation plugin (WPML, Polylang) emits them -- fix the plugin's language-code setting rather than the template |
| Static HTML | the same block of links, pasted into every version |

Never point hreflang at a URL that redirects or is `noindex`.

### html-lang <a name="html-lang"></a>

`<html lang="…">` with the language of the copy (`en`, `en-GB`, `de`). Next.js:
root layout `<html lang="en">`; Pages Router: `pages/_document` `<Html lang="en">`;
Nuxt: `app.head.htmlAttrs.lang`; SvelteKit: `src/app.html`; Gatsby:
`gatsby-ssr` `setHtmlAttributes`; Hugo: `<html lang="{{ site.Language.LanguageCode }}">`;
Jekyll: `lang: en` in `_config.yml` + layout; static: every file.

### viewport <a name="viewport"></a>

`<meta name="viewport" content="width=device-width, initial-scale=1">` in the head
template (Next.js adds it automatically). Mobile-first indexing evaluates the
mobile rendering. [Confidence: Standards-based]

### favicon <a name="favicon"></a> -- input: icon

Next.js App Router: put the icon file at `app/icon.png` (or `.svg`, or
`app/favicon.ico`) -- the file convention emits the tags. Elsewhere:
`<link rel="icon" href="/favicon.ico">` (plus `apple-touch-icon` when the asset
exists). Use the client's existing icon or logo asset; never draw one.

---

## On-page structure

### h1 <a name="h1"></a>

One `<h1>` naming the page's topic. A page with **no** H1 fails; a page with several
is a warning -- several H1s are valid HTML and search engines cope, but one heading
that names the page is the clearer signal. [Confidence: Widely observed convention,
not a documented requirement.]
- **Two or more:** keep the one that names the page; demote the rest to `<h2>`
  (keep their classes; if CSS styles `h1` by tag, add a class that preserves the look).
- **None:** promote the element that already acts as the page title (often an
  `<h2>` or a styled `<div>`/`<p>` in a hero) -- do not add new visible text.
- In a shared layout, a logo wrapped in `<h1>` on every page is the usual cause:
  make it a `<div>`/`<a>` and let each page own its H1.

### img-alt <a name="img-alt"></a>

Every `<img>` needs an `alt` attribute.
- Informative image: describe what it shows *in context*, 5-15 words, from the
  filename, caption and surrounding copy. No "image of", no keyword stuffing.
- Decorative (spacer, background flourish, icon next to text that says the same
  thing): `alt=""` -- empty, not missing.
- Next.js `<Image>` requires `alt`; same rules.

### img-dimensions <a name="img-dimensions"></a>

Images without `width`/`height` shift the layout as they load (CLS).
Run `python3 <SCAN> imgsize <file>` for each image's intrinsic size and add
matching `width`/`height` attributes; keep responsive CSS (`max-width: 100%;
height: auto`) so it still scales. Next.js: `<Image width height>` or `fill` in a
sized parent.

### links-internal <a name="links-internal"></a> -- review

Two findings share this check. It is `review` because both repairs change what a
visitor sees -- where a dead link should now point, and where an orphan should be
linked from, are editorial decisions. Approved, fix what is unambiguous and report
the rest.

**Broken internal links** (the scanner names the page, the href and the status):

- A typo or a moved page: point the link at the live URL. If the old URL had
  traffic or backlinks, also propose a 301 from it (a routing change: name it in
  the report, do not add it unasked).
- A page that was deleted on purpose: remove the link, or link to its replacement.
- Generated links (a nav built from a config, a "related posts" query): fix the
  source list, not the rendered HTML.
- Never "fix" a broken link by creating an empty page at the target.

**Orphan pages** -- indexable pages no other page links to (reported only when every
discovered page was read). An orphan is findable only through the sitemap and gets
no internal authority. Link it from the page a visitor would come from: the section
index, the parent service page, a related article. Where to link it is an editorial
choice; when no natural home is obvious, report it instead of inventing navigation.
A page that should not be found (an ad landing page) should be `noindex` and out of
the sitemap, which removes it from this check.

**Verify:** `links-internal` passes. On a live site the scanner checks a bounded
number of link targets and says how many it left unchecked.

---

## Structured data

### schema-valid <a name="schema-valid"></a>

A JSON-LD block that does not parse is ignored entirely. The scanner gives the
block number and the parser's line/column. Common causes: trailing commas,
unescaped quotes in copy, template variables that render empty (`"name": ,`),
HTML entities. Fix at the template/component, re-render, re-scan.
Generate JSON-LD with `JSON.stringify` (or the platform's JSON filter:
`| jsonify`, `| json`, `{{ . | jsonify }}`), never by string concatenation.

### schema-escape <a name="schema-escape"></a>

JSON-LD injected with `dangerouslySetInnerHTML`/`set:html`/`v-html`/`{@html}` must
escape `<`, or a `</script>` inside any string value breaks out of the tag:

```tsx
dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, '\\u003c') }}
```

### schema-org <a name="schema-org"></a> -- input: brand, site_url

Homepage JSON-LD with an Organization-type entity **and** a WebSite entity. Use
`schema-templates.md` (Organization §1; LocalBusiness §10 for local businesses --
pick the most specific subtype, e.g. `Plumber`, `Dentist`). Fill only real values:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "Organization", "@id": "<site_url>/#organization", "name": "<brand>",
      "url": "<site_url>/", "logo": "<site_url>/<logo>", "sameAs": ["<same_as…>"] },
    { "@type": "WebSite", "@id": "<site_url>/#website", "name": "<brand>",
      "url": "<site_url>/", "publisher": { "@id": "<site_url>/#organization" } }
  ]
}
```

`name` and `url` are required on both entities (the scanner warns without them);
omit `logo`/`sameAs` when those facts are missing. A LocalBusiness additionally
needs a real address and phone -- `input`, never invented. Do not add a
`SearchAction`: Google retired the sitelinks search box in November 2024 and no
longer reads it. `WebSite` itself still matters -- it is what the site name in
search results is taken from.

Placement: Next.js -> a `JsonLd` component in `app/page.tsx` (or the root layout
for site-wide entities); Astro/Vue/Svelte -> the home page or base layout; Hugo/
Jekyll/Eleventy -> the home template; static -> `index.html` `<head>`; WordPress ->
SEO plugin settings first, custom `wp_head` hook only for what it lacks; Shopify ->
`theme.liquid`, checking the theme does not already emit one.

### schema-article <a name="schema-article"></a>

Pages under `/blog/`, `/news/`, `/articles/`, `/posts/`, `/guides/` need `Article`
or `BlogPosting` with `headline`, `datePublished`, `dateModified` (real dates from
front matter/CMS), `author` (`Person` with the real name when the content names
one), `image` when the post has one, `mainEntityOfPage`. Generate it in the post
template from the post's data -- never per post by hand. No author in the data ->
use the Organization as `author`/`publisher` and list "named authors" in the report.
The scanner fails article pages with no Article type and warns when `headline`,
`datePublished` or `author` is missing. Dates must be the post's real dates.

---

## Social sharing

### og-tags <a name="og-tags"></a>

`og:title`, `og:description`, `og:type` on every page (and `og:url`, `og:site_name`).

- **Next.js App Router:** root layout `openGraph: { type: 'website', siteName: BRAND, url: './' }`
  and **no** `openGraph.title`/`description`. With that, Next.js fills `og:title` and
  `og:description` from each page's own `title`/`description`, and `url: './'`
  resolves per route (verified on Next.js 16.4, Dec 2026). A root
  `openGraph.title` would be inherited by every page that does not override the
  whole `openGraph` object. **A page that sets `openGraph` replaces the inherited
  object** -- measured: it loses `og:site_name`, `og:url` and the root share image.
  Keep the shared values in one exported `openGraphDefaults` and spread it:
  `openGraph: { ...openGraphDefaults, type: 'article', url: './' }`
  (`nextjs-implementation.md` §2).
- **Everything else:** emit them in the same head template/component as the title,
  from the same variables, so they can never drift.

### og-image <a name="og-image"></a> -- input: og_image

An absolute `og:image` (1200x630) for link previews.
- Existing asset (`og_image` fact): reference it (Next.js: `openGraph.images`, or
  copy it to `app/opengraph-image.png`).
- **Next.js with no asset:** `app/opengraph-image.tsx` with `ImageResponse` from
  `next/og`, rendering the brand name and the page title as text on a plain
  background (`nextjs-implementation.md` §6). That is derived from existing facts,
  so it counts as `auto` once `brand` is known.
- Other stacks with no asset: ask for one; do not fabricate artwork.
- Relative or `localhost` og:image URLs mean `base-url` is missing.
- **The image has to load.** The scanner requests the homepage's image (or looks for
  the file in the build output) and fails a tag that points at a 404, at a file that
  is not there, or at something that is not an image. Fix the path or add the file;
  never point the tag at an image that does not exist yet.

### twitter-card <a name="twitter-card"></a>

`<meta name="twitter:card" content="summary_large_image">` (or `summary` without an
image). Next.js: root `twitter: { card: 'summary_large_image' }` -- title,
description and image fall back to the Open Graph values. Add `twitter:site` only
with a real handle from `same_as`.

---

## AI search (GEO)

### llms-txt <a name="llms-txt"></a> -- advisory (input: brand, site_url)

A Markdown file at `/llms.txt` (static file in the web root; Next.js `public/llms.txt`).
[Confidence: Experimental. Google's AI features do not use it and two large studies
found no relationship with AI citations -- `geo-optimization.md` §9.] The check is
**advisory**: it never lowers the score, and `/seo-fix` creates the file only when
`llms-txt` is named in `approve=`. Never present it to a client as a visibility fix.
When asked for one, build it from the site's real pages -- titles and descriptions
from the scan's page table:

```markdown
# <brand>

> <one-sentence description taken from the homepage copy>

## Key pages
- [<page title>](<site_url>/<path>): <its meta description>
```

No invented claims, no competitor comparisons unless the site itself makes them.

### ai-crawlers <a name="ai-crawlers"></a> -- review

An AI *search* or *user-initiated* fetcher (OAI-SearchBot, ChatGPT-User,
Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User) is blocked in
robots.txt. That removes the site from those assistants' cited answers. It may be
deliberate: ask, then remove the block -- delete the named group so the crawler falls
back to `*`, or drop its `Disallow: /`. Training crawlers are reported but never
changed without an explicit instruction.

**A warning instead of a failure** means robots.txt allows the crawlers but the live
site's edge refused their user agent (HTTP 403/429 while a browser gets 200). That is
a CDN or WAF bot rule, not code:

- Cloudflare: Security -> Bots -> *AI Scrapers and Crawlers* / "Block AI bots", and
  the managed robots.txt setting; allow the search and user fetchers, keep training
  blocked if the client wants.
- Other CDNs and WAFs: the bot-management or "known bots" rule set.

Vendors verify their crawlers by IP range, so the scanner's request may be refused
where the real crawler is not. Confirm in the CDN dashboard (or its bot analytics)
before telling the client they are blocked. `seo-probe.py bots <url>` shows the full
per-crawler table.

### snippet-eligible <a name="snippet-eligible"></a> -- review

A page can be indexed and still barred from being quoted. The scanner reads the
robots meta tags and `X-Robots-Tag` and reports:

| Directive | Consequence | Status |
|---|---|---|
| `nosnippet`, `max-snippet:0` | No text snippet in Google; the page cannot be a source in AI Overviews or AI Mode | fail (homepage, or over a quarter of pages) / warn |
| `noarchive` | Bing keeps the page out of Copilot answers and grounding | warn |
| `nocache` | Bing limits Copilot to URL, title and snippet | warn |

[Confidence: Standards-based -- Google and Bing documentation; `geo-optimization.md` §7.]

Usually a leftover: an SEO plugin default, a template copied from a paywalled site,
a Next.js `robots: { nosnippet: true }` or `googleBot: { 'max-snippet': 0 }`. It is
`review` because publishers of licensed or paywalled content set it on purpose. Ask;
then remove the directive and set the permissive defaults:

- Next.js: `robots: { index: true, follow: true, googleBot: { 'max-snippet': -1, 'max-image-preview': 'large', 'max-video-preview': -1 } }`
- HTML: `<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">`
- WordPress: the SEO plugin's "robots meta" / "advanced" tab, site-wide and per post.
- A response header (`X-Robots-Tag`): the server, CDN or framework `headers()` config.

To keep one passage out of snippets without blocking the page, wrap it in an element
with `data-nosnippet`.

Two controls are invisible to the scanner -- ask the owner and record the answer:
the Search Console *Search generative AI* setting (a property-level opt-out of AI
Overviews and AI Mode), and a `Content-Signal: ... ai-input=no` line added by a CDN.

### server-rendered <a name="server-rendered"></a> -- review

The page's text only exists after JavaScript runs. Search crawlers render it late
and imperfectly; AI crawlers largely do not execute JavaScript. [Confidence:
Widely observed -- see `react-spa-implementation.md` §1.] Fix options, cheapest
first -- present them, let the user choose:

1. **Prerender public routes at build time** (Vite: `vite-react-ssg`/`vike`
   prerender, or a Playwright snapshot step -- `react-spa-implementation.md` §3).
2. **Move marketing pages to a static/SSR framework** (Next.js, Astro) and keep the
   app behind login as an SPA.
3. Nuxt `ssr: false` / SvelteKit `export const ssr = false`: remove the flag for
   public routes (check why it was set first -- browser-only libraries).

This is structural: approve it separately, implement on its own, verify that the
rendered HTML now carries the copy (`server-rendered` pass, word counts in the page
table), then re-run the page-level fixes.

---

## Performance hygiene

### font-display <a name="font-display"></a>

Append `&display=swap` to Google Fonts stylesheet URLs so text renders while the
font downloads. In Next.js, `next/font` does this and self-hosts -- converting is a
small, safe change, but it touches styling, so keep it to the URL parameter unless
approved.

### scripts-blocking <a name="scripts-blocking"></a> -- review

A `<script src>` in `<head>` with neither `async` nor `defer` (and not
`type="module"`) stops HTML parsing until it has downloaded and run -- it delays
first paint and LCP. [Confidence: Standards-based -- HTML parsing model.]

- A script that only needs the DOM: add `defer` (keeps execution order, runs after
  parsing). An independent script (analytics, a widget loader): `async`.
- Next.js: `next/script` with `strategy="afterInteractive"` (default) or
  `"lazyOnload"`; never a raw `<script>` in a layout's head.
- WordPress: `wp_enqueue_script( ..., array( 'strategy' => 'defer' ) )` (6.3+), or
  the caching plugin's "defer JavaScript" option -- test the page afterwards.
- Leave alone: a script that must run before paint (a theme/dark-mode flash guard,
  an A/B-test anti-flicker snippet). Say so in the report.

It is `review` because execution order can matter: inline code that expects the
library to be loaded breaks when the library is deferred. Change one script, load
the page, check the console.

### next-image <a name="next-image"></a> -- review

Raw `<img>` in a Next.js app misses automatic sizing, lazy loading and modern
formats. Converting needs each image's dimensions (`imgsize`) or a sized parent
for `fill`, and remote images need `images.remotePatterns` in `next.config`. It
can change layout, so it is `review`: convert only when approved, then check
the page visually or against a screenshot.

---

## Live site, no code access (fix pack)

When `/seo-fix` gets a URL and no codebase, nothing can be edited directly. Produce
a **fix pack** instead -- a folder the client or their developer applies:

```
seo-fix-pack/<domain>/
  README.md          what to change, in order, per platform (WordPress plugin
                     settings, Shopify theme files, Webflow/Squarespace/Wix panels)
  robots.txt         the live file merged with the fixes above -- never a blank slate
  llms.txt           only when the client asks for one (advisory -- see llms-txt above)
  schema/home.jsonld.html   <script type="application/ld+json"> ready to paste
  meta/pages.csv     url, current title, proposed title, current description, proposed description
  evidence/          what the pack was built from, saved by the probe's --out:
                     robots.txt, the pages' raw HTML, sitemap-urls.txt
```

Every proposed value follows the rules above: derived from the page's own content,
facts only when verified. Platform instructions come from `cms-implementation.md`.
Re-score the live URL after the client applies the pack to report the change.
