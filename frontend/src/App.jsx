import { useEffect, useState } from 'react'

// For now the page only checks the backend. It proves the full chain works:
// browser -> React -> /api/health -> FastAPI -> PostgreSQL. The real screens
// (search, wishlist, watched list) are built on top of this.
export default function App() {
  // What the API answered: still loading, connected, or an error message.
  const [health, setHealth] = useState({ state: 'loading' })

  // Runs once, right after the page first appears.
  useEffect(() => {
    fetch('/api/health')
      .then(async (response) => {
        const body = await response.json().catch(() => ({}))
        if (response.ok) {
          setHealth({ state: 'ok' })
        } else if (body.database === 'unreachable') {
          setHealth({ state: 'error', message: 'The API is up, but the database is not reachable.' })
        } else {
          // While developing, Vite answers 502 itself when the API isn't running.
          setHealth({ state: 'error', message: 'Could not reach the API. Is Uvicorn running?' })
        }
      })
      .catch(() => {
        setHealth({ state: 'error', message: 'Could not reach the API. Is Uvicorn running?' })
      })
  }, [])

  return (
    <main className="page">
      <h1>Cinelog</h1>
      <p className="tagline">Track the movies and series I watch, and the ones I want to.</p>

      <section className="status" aria-live="polite">
        {health.state === 'loading' && <p>Checking the backend…</p>}
        {health.state === 'ok' && (
          <p className="ok">
            <span className="dot" /> API: ok · Database: connected
          </p>
        )}
        {health.state === 'error' && (
          <p className="error">
            <span className="dot" /> {health.message}
          </p>
        )}
      </section>
    </main>
  )
}
