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
