import type { Metadata } from 'next'
import { notFound } from 'next/navigation'

type Props = { params: Promise<{ id: string }> }

async function getProduct(id: string) {
  return id === 'starter' ? { id, name: 'Starter plan' } : null
}

// Dynamically rendered (no generateStaticParams) and next.config sets no htmlLimitedBots:
// Next.js streams this metadata into <body> for crawlers that do not run JavaScript.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params
  const product = await getProduct(id)
  return { title: product ? product.name : 'Not found' }
}

export default async function Product({ params }: Props) {
  const { id } = await params
  const product = await getProduct(id)
  // loading.tsx has already started the response: this answers HTTP 200, not 404.
  if (!product) notFound()
  return <main><h1>{product.name}</h1></main>
}
