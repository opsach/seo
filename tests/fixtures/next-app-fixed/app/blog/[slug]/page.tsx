import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { JsonLd } from '@/components/JsonLd'
import { getPost } from '@/lib/posts'
import { SITE_URL, openGraphDefaults } from '@/lib/site'

type Props = { params: Promise<{ slug: string }> }

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params
  const post = await getPost(slug)
  if (!post) return {}
  return {
    title: post.title,
    description: post.description,
    // Setting openGraph replaces the inherited object: spread the shared defaults.
    openGraph: { ...openGraphDefaults, type: 'article', url: './', publishedTime: post.published, modifiedTime: post.updated },
  }
}

export default async function PostPage({ params }: Props) {
  const { slug } = await params
  // The lookup runs before any Suspense boundary and this segment has no loading.tsx,
  // so a missing post is a real HTTP 404 rather than a streamed 200.
  const post = await getPost(slug)
  if (!post) notFound()
  return (
    <article>
      <JsonLd
        data={{
          '@context': 'https://schema.org',
          '@type': 'BlogPosting',
          headline: post.title,
          datePublished: post.published,
          dateModified: post.updated,
          author: { '@type': 'Person', name: post.author },
          mainEntityOfPage: `${SITE_URL}/blog/${post.slug}`,
        }}
      />
      <h1>{post.title}</h1>
      <p>{post.body}</p>
      <p><Link href="/">Home</Link></p>
    </article>
  )
}
