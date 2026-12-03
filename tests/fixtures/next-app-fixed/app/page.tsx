import Image from 'next/image'
import Link from 'next/link'
import { JsonLd } from '@/components/JsonLd'

export default function Home() {
  return (
    <main>
      <JsonLd
        data={{
          '@context': 'https://schema.org',
          '@graph': [
            { '@type': 'Organization', '@id': 'https://yourbrand.com/#organization', name: 'YourBrand', url: 'https://yourbrand.com/' },
            { '@type': 'WebSite', '@id': 'https://yourbrand.com/#website', name: 'YourBrand', url: 'https://yourbrand.com/', publisher: { '@id': 'https://yourbrand.com/#organization' } },
          ],
        }}
      />
      <h1>Scheduling software for independent clinics</h1>
      {/* The hero is the LCP element: `preload` (Next.js 16; `priority` before that). */}
      <Image src="/hero.png" alt="Front desk checking the day's bookings" width={1200} height={600} preload />
      <p>
        YourBrand is appointment scheduling software for independent clinics. Patients book online, get reminders by
        text, and join a waitlist that fills cancellations automatically.
      </p>
      <p>
        <Link href="/about">About the team</Link> · <Link href="/blog/first-post">How reminders cut no-shows</Link>
      </p>
    </main>
  )
}
