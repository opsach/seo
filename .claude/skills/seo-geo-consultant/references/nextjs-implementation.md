# Next.js SEO Implementation Guide

Code patterns for SEO in Next.js App Router projects.

> **Verified by building, not by reading.** Every pattern here was built with
> **Next.js 16.4.6 / React 19.3** (December 2026) and its served HTML inspected with
> `seo-probe.py`, as eight different crawlers. `tests/fixtures/next-app-fixed` is the
> same code: it builds, type-checks and scores 10.0 from rendered output. Where 15.x
> differs it is marked **(15.x)**. Pages Router projects: see `fix-playbook.md`.

## Contents
1. [Root metadata](#metadata-api)
2. [Per-page and dynamic metadata](#page-metadata)
3. [Streaming metadata: head tags that land in the body](#streaming-metadata)
4. [Real 404s on dynamic routes](#not-found)
5. [JSON-LD](#json-ld)
6. [Sitemap](#sitemap)
7. [robots.txt](#robots)
8. [Open Graph images](#og-images)
9. [Core Web Vitals](#cwv)
10. [International SEO](#i18n)
11. [Version notes](#versions)

---

## 1. Root metadata <a name="metadata-api"></a>

One module holds the values everything else resolves against:

```ts
// lib/site.ts
export const SITE_URL = 'https://yourdomain.com'
export const BRAND = 'YourBrand'

// A page that sets `openGraph` REPLACES the object it inherits (see §2).
// Spreading these defaults keeps the site name and share image on such pages.
export const openGraphDefaults = {
  siteName: BRAND,
  locale: 'en_US',
  images: [{ url: '/opengraph-image', width: 1200, height: 630, alt: BRAND }],
}

// Every robots.txt group repeats these (see §7).
export const PRIVATE_PATHS = ['/api/', '/admin/']
```

```tsx
// app/layout.tsx
import type { Metadata } from 'next'
import { BRAND, SITE_URL, openGraphDefaults } from '@/lib/site'

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: 'YourBrand -- one-line value proposition',
    template: `%s | ${BRAND}`,
  },
  description: 'What the site offers, in one sentence a searcher would click.',
  // No title or description here: each page's own values fill og:title and
  // og:description (and the twitter:* equivalents).
  openGraph: { ...openGraphDefaults, type: 'website', url: './' },
  twitter: { card: 'summary_large_image' },
  robots: {
    index: true,
    follow: true,
    googleBot: { index: true, follow: true, 'max-image-preview': 'large', 'max-snippet': -1, 'max-video-preview': -1 },
  },
  // './' resolves to each route's own URL. Never '/' here.
  alternates: { canonical: './' },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
```

Measured:

- `alternates: { canonical: './' }` and `openGraph.url: './'` in the root layout render
  `https://yourdomain.com/about` on `/about`. **`canonical: '/'` renders the homepage
  URL on every page that does not override it** -- every inner page then declares
  itself a duplicate of the homepage.
- With `openGraph` set but no `openGraph.title`, `/about` renders `og:title` and
  `twitter:title` from its own `title`. A root `openGraph.title` would be stamped on
  every page.
- `max-snippet: -1` is the unrestricted value. `max-snippet: 0` or `nosnippet` removes
  the page from text snippets and from AI Overviews / AI Mode sources
  (`geo-optimization.md` §7).
- Do not add `keywords`: search engines have ignored the keywords meta tag for years.

---

## 2. Per-page and dynamic metadata <a name="page-metadata"></a>

A static page exports only what differs:

```tsx
// app/about/page.tsx
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'About the team',          // rendered as "About the team | YourBrand"
  description: 'Who builds YourBrand, where the company is based and why it exists.',
}
```

A dynamic route reads its data in `generateMetadata`. `params` is a Promise:

```tsx
// app/blog/[slug]/page.tsx
import type { Metadata } from 'next'
import { getPost } from '@/lib/posts'
import { openGraphDefaults } from '@/lib/site'

type Props = { params: Promise<{ slug: string }> }

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params
  const post = await getPost(slug)
  if (!post) return {}
  return {
    title: post.title,
    description: post.description,
    openGraph: {
      ...openGraphDefaults,           // without this the page loses siteName, locale and the image
      type: 'article',
      url: './',
      publishedTime: post.published,
      modifiedTime: post.updated,
    },
  }
}
```

**Metadata merges shallowly.** Measured: a page that set `openGraph: { type: 'article' }`
on its own lost `og:url`, `og:site_name`, `og:locale` **and the `og:image` from the
root `opengraph-image` file**. Either spread shared defaults as above, or put an
`opengraph-image` file in that route segment (a segment-level image file survives the
override). The scanner's `og-image` check warns on pages left without one.

Pages that must stay out of the index:

```tsx
// app/dashboard/layout.tsx
export const metadata: Metadata = { robots: { index: false, follow: false } }
```

**(15.x)** `params` is also a Promise in 15. In 14 and earlier it was a plain object.

---

## 3. Streaming metadata: head tags that land in the body <a name="streaming-metadata"></a>

Since 15.2, Next.js does not wait for `generateMetadata` on **dynamically rendered**
routes. It sends the page shell first and appends the metadata tags to `<body>` when
they resolve. A built-in list of "HTML-limited" user agents gets the old blocking
behaviour instead.

Measured on 16.4.6 -- where `<title>`, the description, `rel=canonical`, the robots
meta and `og:*` arrive for a dynamic route:

| User agent | Default config | With the fix below |
|---|---|---|
| Bingbot, facebookexternalhit, Twitterbot, Slackbot (in Next's list) | `<head>` | `<head>` |
| A browser | `<body>` | `<body>` (React moves them) |
| Googlebot | `<body>` (it renders JavaScript) | `<body>` |
| **GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot** | **`<body>`** | **`<head>`** |

Statically generated and prerendered pages are unaffected: their metadata is in
`<head>` for everyone.

Next's default list contains no AI crawler, and those crawlers do not run JavaScript,
so nothing ever moves the tags for them. Add them:

```ts
// next.config.ts
import type { NextConfig } from 'next'

// Setting htmlLimitedBots REPLACES the default list, so the default is repeated
// (from next/dist/shared/lib/router/utils/html-bots, 16.4.6) and the AI crawlers
// are appended.
const config: NextConfig = {
  htmlLimitedBots:
    /[\w-]+-Google|Google-[\w-]+|Chrome-Lighthouse|Slurp|DuckDuckBot|baiduspider|yandex|sogou|bitlybot|tumblr|vkShare|quora link preview|redditbot|ia_archiver|Bingbot|BingPreview|applebot|facebookexternalhit|facebookcatalog|Twitterbot|LinkedInBot|Slackbot|Discordbot|WhatsApp|SkypeUriPreview|Yeti|googleweblight|GPTBot|OAI-SearchBot|ChatGPT-User|ClaudeBot|Claude-SearchBot|Claude-User|PerplexityBot|Perplexity-User|Amazonbot|meta-externalagent|CCBot|Bytespider|DuckAssistBot|MistralAI-User/i,
}

export default config
```

Alternatives, both verified:

- `htmlLimitedBots: /.*/` disables streaming metadata for every client. Simplest; the
  cost is that every visitor's first byte waits for `generateMetadata`.
- Render the route statically (`generateStaticParams`, or no request-time data): the
  problem does not arise.

How to see it on any site: `seo-probe.py bots <url>` prints which crawlers receive
head tags in `<body>`; `seo-scan.py` reports it as `meta-in-head`, re-fetching as
Bingbot and four AI crawlers before it decides. A site with the fix passes; a list
that covers only some crawlers is flagged with the names of the rest.

[Confidence: Standards-based for where the tags land (measured; documented by
Next.js) and for Google reading `rel=canonical` from the head only. Experimental for
the effect on AI crawlers -- none documents how it treats head tags found in the
body. The fix costs nothing, so apply it.]

---

## 4. Real 404s on dynamic routes <a name="not-found"></a>

The HTTP status is fixed when the response starts. A `loading.tsx` (or any Suspense
boundary above the lookup) starts it, so `notFound()` called afterwards cannot
change it:

| Route | Missing item returns |
|---|---|
| `[slug]/page.tsx` calls `notFound()`, no `loading.tsx` in the segment or above | **404** |
| Same page with a `loading.tsx` in the segment | **200**, plus an injected `<meta name="robots" content="noindex">` |
| `notFound()` moved into `generateMetadata` as well | still **200** |
| `generateStaticParams` + `export const dynamicParams = false` | **404** |

The injected `noindex` keeps Google from indexing the URL, but every crawler still
receives a success status for a page that does not exist. Look the item up before any
Suspense boundary, and put the loading state *inside* the page:

```tsx
// app/products/[id]/page.tsx  -- no loading.tsx in this segment
import { Suspense } from 'react'
import { notFound } from 'next/navigation'

export default async function ProductPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  const product = await getProduct(id)   // before any Suspense boundary
  if (!product) notFound()               // a real HTTP 404
  return (
    <main>
      <h1>{product.name}</h1>
      <Suspense fallback={<p>Loading reviews…</p>}>
        <Reviews productId={id} />       {/* the slow part still streams */}
      </Suspense>
    </main>
  )
}
```

The scanner probes a missing item under every dynamic route (`not-found`) and names
the `loading` file from source.

---

## 5. JSON-LD <a name="json-ld"></a>

```tsx
// components/JsonLd.tsx
export function JsonLd({ data }: { data: Record<string, unknown> }) {
  return (
    <script
      type="application/ld+json"
      // "<" is escaped so a "</script>" inside any string cannot close the tag
      dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, '\\u003c') }}
    />
  )
}
```

```tsx
// app/page.tsx
import { JsonLd } from '@/components/JsonLd'

export default function HomePage() {
  return (
    <main>
      <JsonLd
        data={{
          '@context': 'https://schema.org',
          '@graph': [
            { '@type': 'Organization', '@id': 'https://yourdomain.com/#organization', name: 'YourBrand', url: 'https://yourdomain.com/' },
            { '@type': 'WebSite', '@id': 'https://yourdomain.com/#website', name: 'YourBrand', url: 'https://yourdomain.com/', publisher: { '@id': 'https://yourdomain.com/#organization' } },
          ],
        }}
      />
      {/* page content */}
    </main>
  )
}
```

Render it from a Server Component so it is in the HTML. Templates for every page type,
and which ones still produce a Google rich result: `schema-templates.md`.

---

## 6. Sitemap <a name="sitemap"></a>

```ts
// app/sitemap.ts
import type { MetadataRoute } from 'next'
import { getAllPosts } from '@/lib/posts'
import { SITE_URL } from '@/lib/site'

const pages = [
  { path: '', updated: '2026-06-02' },
  { path: '/about', updated: '2026-03-10' },
  { path: '/pricing' },                       // no honest date -> no lastModified
]

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const posts = await getAllPosts()
  return [
    ...pages.map((p) => ({ url: `${SITE_URL}${p.path}`, lastModified: p.updated })),
    ...posts.map((p) => ({ url: `${SITE_URL}/blog/${p.slug}`, lastModified: p.updated })),
  ]
}
```

- **Never `lastModified: new Date()`.** It stamps every URL with the build time; the
  scanner flags it (`sitemap-lastmod`) and crawlers learn to ignore the field. Use a
  real change date from the content, or omit the property -- measured: an omitted
  `lastModified` renders no `<lastmod>` at all.
- Leave out `changeFrequency` and `priority`: Google ignores both.
- List only URLs that return 200, are indexable and are their own canonical
  (`sitemap-urls`).

Over 50,000 URLs, split with `generateSitemaps`:

```ts
// app/products/sitemap.ts
import type { MetadataRoute } from 'next'

export async function generateSitemaps() {
  const total = await getProductCount()
  return Array.from({ length: Math.ceil(total / 50000) }, (_, id) => ({ id }))
}

export default async function sitemap(props: { id: Promise<string> }): Promise<MetadataRoute.Sitemap> {
  const id = Number(await props.id)            // a Promise in 16; a plain number in 15
  const products = await getProducts({ offset: id * 50000, limit: 50000 })
  return products.map((p) => ({ url: `https://yourdomain.com/products/${p.slug}`, lastModified: p.updatedAt }))
}
```

---

## 7. robots.txt <a name="robots"></a>

```ts
// app/robots.ts
import type { MetadataRoute } from 'next'
import { PRIVATE_PATHS, SITE_URL } from '@/lib/site'

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [{ userAgent: '*', allow: '/', disallow: PRIVATE_PATHS }],
    sitemap: `${SITE_URL}/sitemap.xml`,
  }
}
```

That is complete: the `*` group already admits every search and AI crawler.

**A named group replaces the `*` group for that crawler.** `{ userAgent: 'GPTBot',
allow: '/' }` added to the rules above would let GPTBot fetch `/api/` and `/admin/`,
because it no longer reads the `*` group at all. If the client wants an explicit AI
group -- or a different policy for some crawlers -- repeat the private paths in it.
`userAgent` accepts an array; measured, it renders consecutive `User-Agent:` lines
sharing one rule set:

```ts
rules: [
  { userAgent: '*', allow: '/', disallow: PRIVATE_PATHS },
  {
    userAgent: ['OAI-SearchBot', 'ChatGPT-User', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User'],
    allow: '/',
    disallow: PRIVATE_PATHS,
  },
  // Declining model training costs no search or citation visibility:
  { userAgent: ['GPTBot', 'ClaudeBot', 'Google-Extended', 'CCBot'], disallow: '/' },
],
```

Which crawler does what: `geo-optimization.md` §6. Training crawlers are the client's
licensing decision -- never add or remove those rules unasked.

---

## 8. Open Graph images <a name="og-images"></a>

```tsx
// app/opengraph-image.tsx  -- the site-wide default
import { ImageResponse } from 'next/og'

export const alt = 'YourBrand'
export const size = { width: 1200, height: 630 }
export const contentType = 'image/png'

export default function OpengraphImage() {
  return new ImageResponse(
    <div style={{ display: 'flex', width: '100%', height: '100%', alignItems: 'center', justifyContent: 'center', fontSize: 96, background: '#0a0a0a', color: '#ffffff' }}>
      YourBrand
    </div>,
    size,
  )
}
```

Per-post images: `params` is a Promise in 16.

```tsx
// app/blog/[slug]/opengraph-image.tsx
import { ImageResponse } from 'next/og'

export const alt = 'Blog post'
export const size = { width: 1200, height: 630 }
export const contentType = 'image/png'

export default async function Image({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params           // (15.x) params is a plain object: `params.slug`
  const post = await getPost(slug)
  return new ImageResponse(
    <div style={{ display: 'flex', width: '100%', height: '100%', alignItems: 'center', padding: 80, fontSize: 64, background: '#0a0a0a', color: '#ffffff' }}>
      {post.title}
    </div>,
    size,
  )
}
```

Measured: both routes answer `200 image/png`, and the page's `og:image` and
`twitter:image` point at them with absolute URLs. Text only -- use the brand name and
the page title. Never draw a logo the client did not supply.

---

## 9. Core Web Vitals <a name="cwv"></a>

Thresholds (75th percentile of real users): LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1
[Standards-based]. Lab tools estimate; field data (CrUX / PageSpeed Insights) decides.

### LCP: the hero image

```tsx
import Image from 'next/image'

// Next.js 16: `preload` (the `priority` prop is deprecated).
<Image src="/hero.jpg" alt="What the image shows" width={1200} height={600} preload sizes="100vw" />

// Or, when a <link rel="preload"> is not wanted:
<Image src="/hero.jpg" alt="What the image shows" width={1200} height={600} loading="eager" fetchPriority="high" sizes="100vw" />
```

Measured on 16.4.6: `preload` and the deprecated `priority` both drop `loading="lazy"`
and emit one `<link rel="preload" as="image">`; `fetchPriority="high"` with
`loading="eager"` renders those attributes and no preload link; an `<Image>` with
none of them renders `loading="lazy"`. Mark **one** image per page. **(15.x)** use
`priority`.

### CLS: dimensions and fonts

```tsx
<Image src="/photo.jpg" alt="..." width={800} height={450} />          // width/height reserve the space
<div style={{ aspectRatio: '16 / 9' }}>{/* embed */}</div>
```

```tsx
import { Inter } from 'next/font/google'
const inter = Inter({ subsets: ['latin'], display: 'swap', variable: '--font-sans' })
// <html lang="en" className={inter.variable}>
```

`next/font` self-hosts the font and sizes the fallback to match, which removes the
layout shift a late web font causes.

### INP: load heavy client code late

`ssr: false` is **only allowed inside a Client Component**. Used in a Server Component
the build fails with *"`ssr: false` is not allowed with `next/dynamic` in Server
Components"* (verified):

```tsx
// components/LazyChart.tsx
'use client'
import dynamic from 'next/dynamic'

const HeavyChart = dynamic(() => import('@/components/HeavyChart'), {
  ssr: false,
  loading: () => <div style={{ height: 256 }} />,   // reserve the space: no layout shift
})

export function LazyChart() {
  return <HeavyChart />
}
```

```tsx
// app/dashboard/page.tsx  (a Server Component)
import { LazyChart } from '@/components/LazyChart'
```

Never use `ssr: false` for content that should be indexed: it is not in the HTML.

Third-party scripts: `next/script` with `strategy="afterInteractive"` or
`"lazyOnload"`; a plain `<script src>` in `<head>` blocks parsing (`scripts-blocking`).

---

## 10. International SEO <a name="i18n"></a>

```
app/
  [locale]/
    layout.tsx
    page.tsx
    blog/[slug]/page.tsx
proxy.ts            # Next.js 16; middleware.ts in 15 and earlier
```

```ts
// proxy.ts
import { NextRequest, NextResponse } from 'next/server'

const locales = ['en', 'de', 'es']
const defaultLocale = 'en'

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl
  if (locales.some((l) => pathname === `/${l}` || pathname.startsWith(`/${l}/`))) return
  const accept = request.headers.get('accept-language') || ''
  const locale = locales.find((l) => accept.toLowerCase().includes(l)) || defaultLocale
  request.nextUrl.pathname = `/${locale}${pathname}`
  return NextResponse.redirect(request.nextUrl)
}

export const config = { matcher: ['/((?!_next|api|favicon.ico|.*\\..*).*)'] }
```

Measured: `/` answers 307 to `/en` (to `/de` with `Accept-Language: de`), `/pricing`
to `/en/pricing`, and `/sitemap.xml` and `/robots.txt` are left alone. Search crawlers
send no `Accept-Language`, so they always land on the default locale: every locale
must also be reachable by plain links and listed in the sitemap.

**Close the catch-all.** A root `[locale]` segment matches *any* first path segment.
Measured without the two lines below: `/robots.txt`, `/favicon.ico` and
`/wp-login.php` each rendered the homepage with HTTP 200. With them, all three
return 404:

```tsx
// app/[locale]/layout.tsx  -- the root layout
export const dynamicParams = false          // an unknown first segment is a 404, not a page
export function generateStaticParams() {
  return [{ locale: 'en' }, { locale: 'de' }, { locale: 'es' }]
}

export default async function RootLayout({ children, params }: { children: React.ReactNode; params: Promise<{ locale: string }> }) {
  const { locale } = await params
  return (
    <html lang={locale}>
      <body>{children}</body>
    </html>
  )
}
```

```tsx
// app/[locale]/page.tsx
export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params
  return {
    alternates: {
      canonical: `/${locale}`,
      languages: { en: '/en', de: '/de', es: '/es', 'x-default': '/en' },   // every version, itself included
    },
  }
}
```

The rules the scanner's `hreflang` check enforces: valid codes (`en`, `en-GB` -- a
hyphen, never an underscore), absolute URLs (`metadataBase` makes them so), a
self-reference, return links from every version, and an `x-default`.

Measured output on `/de/pricing`: `<html lang="de">`, a canonical of
`https://yourdomain.com/de/pricing`, and four absolute `hreflang` links (en, de, es,
x-default) including the page itself.

```ts
// app/sitemap.ts -- the same alternates, for crawlers that read the sitemap
const locales = ['en', 'de', 'es']

export default function sitemap(): MetadataRoute.Sitemap {
  return ['', '/pricing'].flatMap((route) =>
    locales.map((locale) => ({
      url: `${SITE_URL}/${locale}${route}`,
      alternates: { languages: Object.fromEntries(locales.map((l) => [l, `${SITE_URL}/${l}${route}`])) },
    })),
  )
}
```

Next.js renders these as `<xhtml:link rel="alternate" hreflang="…">` entries.

---

## 11. Version notes <a name="versions"></a>

| | 15.x | 16.x |
|---|---|---|
| `params` / `searchParams` in pages, layouts, `generateMetadata` | Promise (sync access warns) | Promise (sync access removed) |
| `params` in `opengraph-image`, `icon`; `id` in `sitemap` | plain values | Promises |
| LCP image prop | `priority` | `preload` (`priority` deprecated) |
| Request interception file | `middleware.ts` | `proxy.ts` (`middleware.ts` warns as deprecated; codemod: `npx @next/codemod@canary middleware-to-proxy .`) |
| Streaming metadata + `htmlLimitedBots` | from 15.2 | yes |
| `next lint` | available | removed -- run ESLint directly |

Check the project's version with `seo-scan.py detect` before applying a pattern, and
build after every change: `npm run build` is the test.
