export const SITE_URL = 'https://yourbrand.com'
export const BRAND = 'YourBrand'

// A page that sets `openGraph` replaces the object it inherits from the root layout.
// Spreading these defaults keeps the site name and the share image on such pages.
export const openGraphDefaults = {
  siteName: BRAND,
  locale: 'en_US',
  images: [{ url: '/opengraph-image', width: 1200, height: 630, alt: BRAND }],
}

// Paths no crawler should fetch. Every robots.txt group repeats them: a crawler with
// its own group does not inherit the `*` group's rules.
export const PRIVATE_PATHS = ['/api/', '/admin/']
