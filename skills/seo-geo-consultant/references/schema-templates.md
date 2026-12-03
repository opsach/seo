# JSON-LD Schema Templates

Templates for the page types that matter, as plain JSON-LD so they work on any stack.
Fill them with the site's real values; delete a property rather than invent its value.

How to emit them:

- **Server-side, in the HTML.** A block injected by JavaScript after load is invisible
  to crawlers that do not render.
- Next.js: the `JsonLd` component in `nextjs-implementation.md` §5 (it escapes `<`).
  Astro: `<script type="application/ld+json" set:html={JSON.stringify(data)} />`.
  Hugo: `{{ $data | jsonify | safeJS }}`. WordPress: the SEO plugin first, a `wp_head`
  hook only for what it lacks. Shopify: a snippet rendered from `theme.liquid`.
- Generate from data (`JSON.stringify`, `| jsonify`, `| json`) -- never by
  concatenating strings.
- TypeScript projects can type the objects with `schema-dts` (`npm install schema-dts`).

## Contents
1. [What still earns a Google rich result](#status)
2. [Rules](#rules)
3. [Organization + WebSite (homepage)](#organization)
4. [BreadcrumbList](#breadcrumb)
5. [Article / BlogPosting and the author](#article)
6. [SoftwareApplication (SaaS product page)](#software)
7. [Product: a SaaS plan](#product)
8. [Product: a physical product (e-commerce)](#product-ecommerce)
9. [LocalBusiness](#localbusiness)
10. [FAQPage and HowTo](#faq)
11. [Which schema on which page](#combining)

---

## 1. What still earns a Google rich result <a name="status"></a>

Markup has two jobs: making a page *eligible for a visual feature*, and stating facts
unambiguously. Google has been retiring features, so tell the client which job a
type still does. Status as of **December 2026** [Standards-based -- Google Search
Central documentation and blog; re-check before promising a feature]:

| Type | Google feature today | Use it for |
|---|---|---|
| `Organization` | Logo, knowledge panel details, merchant info | Every site |
| `WebSite` | The **site name** shown in results | Every site |
| `WebSite` + `SearchAction` | None -- the sitelinks search box was retired on 21 Nov 2024 | Do not add |
| `BreadcrumbList` | Breadcrumb trail in results | Interior pages |
| `Article` / `BlogPosting` / `NewsArticle` | Article appearance (headline, image, date) | Editorial pages |
| `ProfilePage` + `Person` | Author / creator details | Author pages |
| `Product` (+ `Offer`) | Product snippets, merchant listings | Anything with a price |
| `Review` / `AggregateRating` | Stars -- **not** for reviews of your own business on your own site (see Rules) | Products, software, recipes, courses |
| `LocalBusiness` (subtypes) | Local knowledge panel, hours, map | Businesses with premises or a service area |
| `SoftwareApplication` | Software rich result (needs a price and a rating or review) | App and SaaS pages |
| `Event`, `JobPosting`, `Recipe`, `VideoObject` | Their own rich results | When the page is one |
| `FAQPage` | **None.** Limited to government and health sites in 2023; removed entirely on 7 May 2026 | Optional: Google says it still reads the markup to understand the page |
| `HowTo` | None -- removed in September 2023 | Optional |
| Book Actions, Course Info, ClaimReview, Estimated Salary, Learning Video, Special Announcement, Vehicle Listing | None -- retired in June 2025 | Do not add |
| Practice Problems; Dataset (in web search) | None -- retired from January 2026 | Do not add |

Retired markup is harmless: it causes no errors and no penalty, so removing it from a
client site is tidying, not a fix. Never bill "FAQ schema for rich snippets".

---

## 2. Rules <a name="rules"></a>

1. **Markup describes what the page shows.** Every value must be visible on the page
   or true of it. Markup for content that is not there is a spam-policy violation.
2. **No invented facts.** Ratings, review counts, prices, addresses, opening hours,
   author credentials, founding dates: real, or absent.
3. **No self-serving stars.** Reviews of a business hosted on that business's own
   site -- `LocalBusiness` or `Organization` with `aggregateRating` -- are not
   eligible for review stars (Google, Sept 2019). Ratings belong on products,
   software, recipes and the like, and must match ratings shown on the page.
4. **One identity, linked by `@id`.** Define the Organization once
   (`https://yourdomain.com/#organization`) and refer to it from every other block
   with `{ "@id": "…" }`. Three slightly different Organization blocks describe three
   organisations.
5. **Dates are real.** `dateModified` changes when the content changes.
6. **One type per job.** Two plugins both emitting `Product` or `Organization` is the
   commonest CMS schema defect: find the duplicate, keep one.
7. **Validate by parsing, then by eye.** `seo-probe.py page <url> --json` proves each
   block parses and lists its types; Google's Rich Results Test shows eligibility.

---

## 3. Organization + WebSite (homepage) <a name="organization"></a>

One connected graph on the homepage. The scanner's `schema-org` check requires an
Organization-type entity and a `WebSite`, each with `name` and `url`.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://yourdomain.com/#organization",
      "name": "YourBrand",
      "url": "https://yourdomain.com/",
      "logo": "https://yourdomain.com/logo.png",
      "description": "One sentence, taken from the homepage, saying what the company does.",
      "sameAs": [
        "https://www.linkedin.com/company/yourbrand",
        "https://github.com/yourbrand"
      ],
      "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "customer support",
        "email": "support@yourdomain.com"
      }
    },
    {
      "@type": "WebSite",
      "@id": "https://yourdomain.com/#website",
      "name": "YourBrand",
      "alternateName": "YB",
      "url": "https://yourdomain.com/",
      "publisher": { "@id": "https://yourdomain.com/#organization" }
    }
  ]
}
```

- `sameAs`: only profiles that exist and belong to the business. It is how search
  engines and AI systems tie the site to the same entity elsewhere.
- `alternateName`: only if people really use a short form. Omit otherwise.
- `logo`: a real file, ideally square and at least 112 px. Missing asset -> omit.
- A local business uses its `LocalBusiness` subtype *as* the Organization entity (§9).

---

## 4. BreadcrumbList <a name="breadcrumb"></a>

On interior pages, mirroring the visible breadcrumb or the URL hierarchy.

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://yourdomain.com/" },
    { "@type": "ListItem", "position": 2, "name": "Blog", "item": "https://yourdomain.com/blog" },
    { "@type": "ListItem", "position": 3, "name": "How reminders cut no-shows" }
  ]
}
```

The last item is the current page and needs no `item`.

---

## 5. Article / BlogPosting and the author <a name="article"></a>

The scanner's `schema-article` check requires the type on article-like URLs and warns
when `headline`, `datePublished` or `author` is missing.

```json
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "@id": "https://yourdomain.com/blog/reminders-cut-no-shows#article",
  "headline": "How automated reminders reduce patient no-shows",
  "description": "Two reminders and a one-tap reschedule link: the pattern that cuts silent no-shows.",
  "image": ["https://yourdomain.com/blog/reminders/cover-16x9.jpg"],
  "datePublished": "2026-05-14",
  "dateModified": "2026-06-02",
  "author": {
    "@type": "Person",
    "@id": "https://yourdomain.com/team/dana-reyes#person",
    "name": "Dana Reyes",
    "url": "https://yourdomain.com/team/dana-reyes"
  },
  "publisher": { "@id": "https://yourdomain.com/#organization" },
  "mainEntityOfPage": "https://yourdomain.com/blog/reminders-cut-no-shows"
}
```

- `author.url` should be a page about the author on the site. No named author in the
  data -> use the Organization as `author` and report "named authors" as content work.
- Build it in the post template from the post's own fields; never per post by hand.

The author page:

```json
{
  "@context": "https://schema.org",
  "@type": "ProfilePage",
  "mainEntity": {
    "@type": "Person",
    "@id": "https://yourdomain.com/team/dana-reyes#person",
    "name": "Dana Reyes",
    "jobTitle": "Head of Customer Success",
    "description": "Dana ran front desks at three clinics before joining YourBrand.",
    "image": "https://yourdomain.com/team/dana-reyes.jpg",
    "worksFor": { "@id": "https://yourdomain.com/#organization" },
    "sameAs": ["https://www.linkedin.com/in/danareyes"]
  }
}
```

---

## 6. SoftwareApplication (SaaS product page) <a name="software"></a>

```json
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "YourProduct",
  "url": "https://yourdomain.com/product",
  "description": "What the software does, in one sentence from the page.",
  "applicationCategory": "BusinessApplication",
  "operatingSystem": "Web",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  },
  "publisher": { "@id": "https://yourdomain.com/#organization" }
}
```

- `offers.price` is the entry price as shown on the page (`"0"` for a free tier).
- Google's software rich result also needs `aggregateRating` or `review`. Add
  `"aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.6", "ratingCount": "212" }`
  **only** with real ratings that are displayed on the page; without them, leave it
  out and accept that there is no star snippet.

---

## 7. Product: a SaaS plan <a name="product"></a>

One `Product` per plan on a pricing page, when plans have fixed public prices.

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "YourProduct Pro",
  "description": "The Pro plan: unlimited projects and priority support.",
  "brand": { "@type": "Brand", "name": "YourBrand" },
  "offers": {
    "@type": "Offer",
    "url": "https://yourdomain.com/pricing",
    "price": "49",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock"
  }
}
```

"Contact us" pricing has no `price`: do not mark it up as an Offer.

---

## 8. Product: a physical product (e-commerce) <a name="product-ecommerce"></a>

Standard shop themes emit most of this; audit what is there before adding a second
block. Merchant listings need `name`, `image` and an `Offer` with `price`,
`priceCurrency` and `availability`; shipping and returns make the listing richer.

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Trail Running Shoe -- Men's",
  "image": ["https://yourdomain.com/img/trail-shoe-1x1.jpg", "https://yourdomain.com/img/trail-shoe-4x3.jpg"],
  "description": "A lightweight trail shoe with a rock plate and 4 mm lugs.",
  "sku": "TRS-M-001",
  "gtin13": "0123456789012",
  "brand": { "@type": "Brand", "name": "YourBrand" },
  "offers": {
    "@type": "Offer",
    "url": "https://yourdomain.com/products/trail-running-shoe",
    "price": "129.00",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock",
    "itemCondition": "https://schema.org/NewCondition",
    "shippingDetails": {
      "@type": "OfferShippingDetails",
      "shippingRate": { "@type": "MonetaryAmount", "value": "5.00", "currency": "USD" },
      "shippingDestination": { "@type": "DefinedRegion", "addressCountry": "US" }
    },
    "hasMerchantReturnPolicy": {
      "@type": "MerchantReturnPolicy",
      "applicableCountry": "US",
      "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
      "merchantReturnDays": 30,
      "returnMethod": "https://schema.org/ReturnByMail",
      "returnFees": "https://schema.org/FreeReturn"
    }
  },
  "aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.5", "reviewCount": "87" }
}
```

- Price and availability must match the page **and** the Merchant Center feed;
  mismatches get listings disapproved.
- `gtin`/`sku`: real identifiers only. `aggregateRating`: only with reviews shown on
  the page.
- Variants (size, colour): a `ProductGroup` with `hasVariant`, or one `Product` per
  variant URL -- follow what the platform already emits.
- Out of stock: keep the page and set `availability` to `OutOfStock`; do not 404 a
  product that will return.

---

## 9. LocalBusiness <a name="localbusiness"></a>

On the homepage or the location page of a business with premises or a service area.
Use the most specific subtype that fits (`Restaurant`, `Dentist`, `Plumber`,
`LegalService`, `AutoRepair`, …); fall back to `LocalBusiness`. Full local workflow:
`local-seo.md`.

```json
{
  "@context": "https://schema.org",
  "@type": "Restaurant",
  "@id": "https://yourdomain.com/#organization",
  "name": "YourBrand Kitchen",
  "url": "https://yourdomain.com/",
  "image": "https://yourdomain.com/img/storefront.jpg",
  "telephone": "+1-555-555-0100",
  "priceRange": "$$",
  "servesCuisine": "Italian",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "123 Main Street",
    "addressLocality": "Austin",
    "addressRegion": "TX",
    "postalCode": "78701",
    "addressCountry": "US"
  },
  "geo": { "@type": "GeoCoordinates", "latitude": 30.2672, "longitude": -97.7431 },
  "openingHoursSpecification": [
    { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "11:00", "closes": "22:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday", "Sunday"], "opens": "10:00", "closes": "23:00" }
  ],
  "menu": "https://yourdomain.com/menu",
  "sameAs": ["https://www.facebook.com/yourbrandkitchen", "https://www.instagram.com/yourbrandkitchen"]
}
```

- **NAP must match exactly** -- name, address, phone here, in the page text, on the
  Google Business Profile and on every listing.
- Every value is a fact the client supplies or the page already shows: `input`, never
  invented. No address on the site (a service-area business) -> use `areaServed`
  and omit `address` street details.
- Several locations: one location page each, each with its own block and its own
  `@id` (`…/locations/austin#business`), all pointing at the parent with
  `parentOrganization`.
- No `aggregateRating` here (Rule 3).

---

## 10. FAQPage and HowTo <a name="faq"></a>

Neither produces a Google rich result any more (§1). Both are still valid schema.org,
and Google has said it continues to read FAQ markup to understand a page.

- A visible, genuinely useful FAQ section is worth having for readers; marking it up
  is optional and costs little. [Confidence: Experimental for any AI-citation effect.]
- Do not add FAQ sections *in order to* carry markup, and never mark up questions that
  are not on the page.

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Is there a free plan?",
      "acceptedAnswer": { "@type": "Answer", "text": "Yes. The free plan covers up to three users." }
    }
  ]
}
```

---

## 11. Which schema on which page <a name="combining"></a>

| Page | Primary | Also |
|---|---|---|
| Homepage | `Organization` + `WebSite` (one graph) | -- |
| Local business homepage / location page | `LocalBusiness` subtype (as the Organization) + `WebSite` | -- |
| Product / feature page (SaaS) | `SoftwareApplication` | `BreadcrumbList` |
| Pricing page | `Product` per plan with `Offer` | `BreadcrumbList` |
| Product page (shop) | `Product` with `Offer`, shipping, returns | `BreadcrumbList` |
| Category / collection page | `BreadcrumbList` | `ItemList` of the products, when the platform emits it |
| Blog post / guide | `BlogPosting` / `Article` with `Person` author | `BreadcrumbList` |
| Author page | `ProfilePage` + `Person` | `BreadcrumbList` |
| About page | reference the Organization by `@id` | `BreadcrumbList` |
| Docs / tutorial | `TechArticle` | `BreadcrumbList` |
| Video page | `VideoObject` | -- |
| Event page | `Event` | -- |

Two or three blocks per page is normal. More is usually a plugin duplicating another.
