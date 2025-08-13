import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'AI Notes App',
  description: 'Summarization, tagging, and search powered by Gemini',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
