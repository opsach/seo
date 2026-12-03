import type { Metadata } from 'next'
import Link from 'next/link'

export const metadata: Metadata = {
  title: 'About the team',
  description: 'Why YourBrand exists: a family clinic lost a day a week to phone tag, and every feature since was asked for by a receptionist.',
}

export default function About() {
  return (
    <main>
      <h1>About YourBrand</h1>
      <p>We started YourBrand after watching a family clinic lose a day a week to phone tag.</p>
      <p><Link href="/">Home</Link></p>
    </main>
  )
}
