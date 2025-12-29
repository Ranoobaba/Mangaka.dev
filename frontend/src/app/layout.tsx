import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Mangaka.dev - Anime Storyboard Generator',
  description: 'Generate anime-style storyboards from style snippets',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}

