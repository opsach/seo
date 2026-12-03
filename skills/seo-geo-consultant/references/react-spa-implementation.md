# React SPA SEO Implementation (Vite / CRA)

SEO for client-side React apps with no server-rendering framework. Read this when the
project is Vite or Create React App and moving to Next.js or Astro is not on the
table right now.

> **Verified by building.** §2 and §3 were built with **Vite 7.3 / React 19.3 /
> react-router 7.18** (December 2026): the output was scored with `seo-scan.py` before
> and after (5.0 -> 8.2 on a three-route app, the remaining failures being a
> placeholder domain and missing robots/sitemap files), then loaded in a headless
> browser to confirm hydration is clean.

## 1. The Honest Reality Check (Tell the Client This First)

A client-rendered SPA serves an empty HTML shell; content appears only after
JavaScript executes.

- **Googlebot** renders JavaScript, but rendering is queued and delayed, and
  mistakes (blocked resources, render errors) silently produce blank pages in
  the index. [Standards-based -- Google documentation]
- **AI crawlers do not execute JavaScript**, as far as anyone has observed. GPTBot,
  OAI-SearchBot, ClaudeBot and PerplexityBot read the raw HTML response. A pure SPA
  is an empty page to them. [Widely observed]
- **Social link previews** read raw HTML too: every shared link shows the shell's
  title and no image.

The scanner reports this as `server-rendered` (an **empty** `<div id="root">` with
almost no text in the HTML). The recommendation ladder, best to worst:

| Option | When |
|---|---|
| 1. Prerender the public routes at build time (§3) | A finite set of public routes; the stack stays as it is. Usually the right first move |
| 2. Move public/marketing pages to a static or server-rendered framework (Next.js, Astro) and keep the app an SPA behind login | SEO matters and there is budget. Split `www` (marketing) from `app` (SPA) |
| 3. Server-render the SPA (Vike, React Router framework mode) | Dynamic public content that cannot be enumerated at build time, and engineering capacity |
| 4. Dynamic rendering (a prerender proxy for bots only) | Last resort. Google calls it a workaround; it adds infrastructure and its bot list goes stale -- today's lists rarely name the AI crawlers |

If the audit finds a pure SPA with content that should rank, that is a **Critical**
finding however good the meta tags are.

## 2. Head tags per route

### React 19: no library needed

React 19 moves `<title>`, `<meta>` and `<link>` rendered anywhere in the component
tree into `<head>`. Measured: one `<title>` in the document, updated on client-side
navigation, no console errors.

```jsx
// src/Seo.jsx
const SITE = 'https://yourdomain.com'
const BRAND = 'YourBrand'

export function Seo({ title, description, path, type = 'website', image = '/og-default.png', jsonLd }) {
  const url = SITE + path
  return (
    <>
      <title>{`${title} | ${BRAND}`}</title>
      <meta name="description" content={description} />
      <link rel="canonical" href={url} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:url" content={url} />
      <meta property="og:type" content={type} />
      <meta property="og:site_name" content={BRAND} />
      <meta property="og:image" content={SITE + image} />
      <meta name="twitter:card" content="summary_large_image" />
      {jsonLd && (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, '\\u003c') }} />
      )}
    </>
  )
}
```

```jsx
// in each route component
<Seo title="Pricing" description="What YourBrand costs: a free plan and one paid plan." path="/pricing" />
```

**Remove the static `<title>` and description from `index.html`.** React adds its
own; a title left in the shell stays in the document as a second, different
`<title>` -- measured, and the scanner fails it (`title`: "2 `<title>` tags with
different text"). Keep `charset`, `viewport`, the favicon and `<html lang>` in the
shell.

Never put a canonical in `index.html` either: every route would declare itself a
duplicate of the homepage.

### React 18 and earlier

Use `react-helmet-async` (the original `react-helmet` is unmaintained): wrap the app
in `<HelmetProvider>` and render the same tags inside `<Helmet>`.

**Either way, these tags exist only after JavaScript runs.** Crawlers that fetch raw
HTML see nothing of them until the routes are prerendered. A head manager alone fixes
the browser tab and nothing else -- say so in the audit.

## 3. Prerendering public routes (Vite)

Build the app, open each public route in a headless browser, and save the HTML the
browser ends up with. Verified script:

```js
// scripts/prerender.mjs -- run after `vite build`
import { copyFile, mkdir, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { chromium } from 'playwright'
import { preview } from 'vite'

const ROUTES = ['/', '/pricing', '/about']          // every public route; keep in step with the router
const PORT = 4173
const DIST = 'dist'

// The untouched shell becomes 404.html: static hosts serve it with HTTP 404 for
// unknown paths, and the client router still renders its "not found" view.
await copyFile(path.join(DIST, 'index.html'), path.join(DIST, '404.html'))

const server = await preview({ preview: { port: PORT, strictPort: true } })
const browser = await chromium.launch()
const pages = []
try {
  const page = await browser.newPage()
  for (const route of ROUTES) {
    await page.goto(`http://localhost:${PORT}${route}`, { waitUntil: 'networkidle' })
    await page.waitForSelector('h1')                 // the route has rendered
    pages.push([route, '<!doctype html>\n' + (await page.evaluate(() => document.documentElement.outerHTML))])
  }
} finally {
  await browser.close()
  await new Promise((resolve) => server.httpServer.close(resolve))
}
// Written only after every route is captured: the preview server answers unknown
// paths with dist/index.html, which must stay the empty shell until then.
for (const [route, html] of pages) {
  const file = path.join(DIST, route === '/' ? 'index.html' : `${route.replace(/^\/|\/$/g, '')}/index.html`)
  await mkdir(path.dirname(file), { recursive: true })
  await writeFile(file, html)
  console.log(`prerendered ${route} -> ${file}`)
}
```

```json
"scripts": { "build": "vite build && node scripts/prerender.mjs" },
"devDependencies": { "playwright": "^1" }
```

CI needs the browser once: `npx playwright install chromium`.

Three things make it work:

1. **Hydrate instead of re-rendering**, so the browser attaches to the prerendered
   HTML rather than throwing it away:

   ```jsx
   // src/main.jsx
   import { createRoot, hydrateRoot } from 'react-dom/client'

   const root = document.getElementById('root')
   const app = (<BrowserRouter><App /></BrowserRouter>)
   if (root.hasChildNodes()) hydrateRoot(root, app)
   else createRoot(root).render(app)
   ```

2. **Routes must render the same HTML with no data.** Content fetched from an API on
   mount is captured only if it has arrived when the page goes network-idle; wait for
   a selector that proves it has. Content that differs per visitor does not belong
   in a prerendered page.

3. **Remove the catch-all rewrite.** SPA hosting usually rewrites every path to
   `/index.html` with HTTP 200. After prerendering, `index.html` *is the homepage*,
   so that rule would serve the homepage for every unknown URL. Delete it and let the
   host serve `404.html` with a real 404:

   | Host | Change |
   |---|---|
   | Netlify | delete `/* /index.html 200` from `_redirects` / `netlify.toml` |
   | Vercel | delete the `"rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]` entry |
   | Cloudflare Pages, GitHub Pages | nothing: a `404.html` in the output is already used |
   | nginx | `try_files $uri $uri/index.html =404;` and `error_page 404 /404.html;` |

   Routes that stay client-only (an app behind login) need their own rewrite to a
   copy of the shell -- save one as `dist/app-shell.html` before the loop and point
   `/app/*` at it.

Measured result: every prerendered route carries its copy, one `<title>`, its
description, canonical, Open Graph tags and JSON-LD in the raw HTML; an unknown path
answers 404; `server-rendered`, `title-unique`, `not-found` and `meta-in-head` pass.

This is `review` in the fix plan: it changes the build and the hosting rules. Approve
it on its own, verify it, then do the page-level fixes.

Alternatives when a browser in CI is unwelcome: `vite-react-ssg` or Vike's prerender
mode render on the server without a browser, at the cost of restructuring the entry
point.

## 4. SPA-Specific Audit Traps

- **Soft 404s everywhere.** The catch-all rewrite returns 200 for `/any-garbage-url`.
  The scanner probes an unknown path, an unknown path per section and an unknown
  file (`not-found`).
- **One title for every page** in `index.html` -- duplicate titles and descriptions
  across the whole site until the routes are prerendered (`title-unique`).
- **robots.txt and sitemap.xml** -- put them in `public/`. Generate the sitemap in a
  build script from the same `ROUTES` list the prerender step uses; do not
  hand-maintain it.
- **Route-based code splitting** (`React.lazy`) helps LCP/INP but does not fix
  crawlability -- don't let performance wins mask the rendering problem.
- **Hash routing (`/#/pricing`)** is not indexable as separate pages. Migrate to
  history routing before doing anything else.
- **Links must be `<a href>`.** A `<div onClick={navigate}>` is not a link to a
  crawler; use the router's `<Link>`.
- **A mount point with content is not an SPA.** `<div id="root">` or `<div id="app">`
  wrapped around server-rendered copy is how many server-rendered sites are built;
  only an *empty* one is evidence of client rendering.

## 5. What to Put in the Audit Report

For a pure SPA, the findings block should look like:

1. **[Critical] Client-only rendering** -- an empty page to AI crawlers and social
   previews, delayed and fragile for Google. Evidence: the scanner's
   `server-rendered` result and the word count in the raw HTML.
   Recommendation: prerender the public routes (impact 5, effort 2-3).
2. **[Critical] Soft 404s** -- unknown URLs return 200.
3. **[Important] One title and description for every route** -- fixed by the same
   prerendering step plus a per-route `Seo` component.

Frame prerendering as the 0-30 day item and a move of the marketing pages to a
static or server-rendered framework as the structural option (31-90 days), if the
content will grow beyond what a route list can enumerate.
