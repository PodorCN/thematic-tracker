import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { fetchCommentary, fetchSnapshot, fmtUtc } from '@/lib/api'
import type { Commentary } from '@/types/theme'

// Archive — source library for the current market snapshot
export default function Archive() {
  const [edition, setEdition] = useState<{ data: Commentary; asOfUtc: string } | null>(null)
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([fetchCommentary(), fetchSnapshot()])
      .then(([data, snapshot]) => setEdition({ data, asOfUtc: snapshot.as_of_utc }))
      .catch((e) => setErr(e.message))
  }, [])

  if (err) return <div className="w-full p-8 t-body num-down sm:px-6 lg:px-10">Load failed: {err}</div>
  if (!edition) return <div className="w-full p-8 t-explainer sm:px-6 lg:px-10">Loading…</div>

  const { data, asOfUtc } = edition

  return (
    <div className="w-full px-4 sm:px-6 lg:px-10">
      <section className="border-b border-gray-200 py-7">
        <p className="t-kicker">Archive · Research commentary</p>
        <h1 className="t-headline mt-3">Source library</h1>
        <p className="t-explainer mt-2">Market data as of {fmtUtc(asOfUtc)}. Research sources for this snapshot.</p>
      </section>
      <div>
        {data.sources.map((s, i) => (
          <div key={i} className="border-b border-gray-200 py-5">
            <div className="flex flex-wrap items-baseline gap-x-3">
              <span className="t-kicker text-gray-900">{s.firm}</span>
              <a href={s.url} target="_blank" rel="noreferrer" className="t-body font-bold link-ed">
                {s.title} ↗
              </a>
            </div>
            <p className="t-body mt-1.5 max-w-3xl text-gray-700">{s.key_takeaway}</p>
            <p className="t-explainer mt-1.5">
              Related:
              {s.related_themes.map((t, j) => (
                <span key={t}>
                  {j > 0 && ' · '}
                  <Link to={`/theme/${t}`} className="link-ed">
                    {t}
                  </Link>
                </span>
              ))}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}
