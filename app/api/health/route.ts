// Proxy health to backend (optional helper)
import { NextResponse } from 'next/server'

export async function GET() {
  const base = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'
  try {
    const res = await fetch(`${base}/api/health`)
    const data = await res.json()
    return NextResponse.json(data)
  } catch (e) {
    return NextResponse.json({ ok: false }, { status: 500 })
  }
}
