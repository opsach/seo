import type { MetadataRoute } from 'next'
import { getAllPosts } from '@/lib/posts'
import { SITE_URL } from '@/lib/site'

// lastModified is a real change date, or it is left out. `new Date()` here would stamp
// every URL with the build time and teach crawlers to ignore the field.
const pages = [
  { path: '', updated: '2026-06-02' },
  { path: '/about', updated: '2026-03-10' },
]

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const posts = await getAllPosts()
  return [
    ...pages.map((p) => ({ url: `${SITE_URL}${p.path}`, lastModified: p.updated })),
    ...posts.map((p) => ({ url: `${SITE_URL}/blog/${p.slug}`, lastModified: p.updated })),
  ]
}
