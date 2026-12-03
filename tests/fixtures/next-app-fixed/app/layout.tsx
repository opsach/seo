import type { Metadata } from 'next'
import { BRAND, SITE_URL, openGraphDefaults } from '@/lib/site'

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: 'YourBrand -- Scheduling Software for Clinics',
    template: `%s | ${BRAND}`,
  },
  description: 'Appointment scheduling for independent clinics: online booking, text reminders and a waitlist that refills cancelled slots.',
  // No title or description here: each page's own values fill og:title and og:description.
  openGraph: { ...openGraphDefaults, type: 'website', url: './' },
  twitter: { card: 'summary_large_image' },
  // './' resolves to each route's own URL. '/' would make every page canonical to the homepage.
  alternates: { canonical: './' },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
