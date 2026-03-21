import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import './App.css'

// Icones SVG vectorielles
const ClipboardIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect x="8" y="2" width="8" height="4" rx="1" ry="1"></rect></svg>
)
const SearchIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
)
const MicIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>
)
const SparkleIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 3v18"></path><path d="M3 12h18"></path><path d="M7 7l10 10"></path><path d="M17 7L7 17"></path></svg>
)
const LinkIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M10 13a4 4 0 0 0 5.656 0l4-4a4 4 0 0 0-5.656-5.656l-1.1 1.1"></path><path d="M14 11a4 4 0 0 0-5.656 0l-4 4a4 4 0 0 0 5.656 5.656l1.1-1.1"></path></svg>
)

function App() {
  const [keyword, setKeyword] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [history, setHistory] = useState([])

  const fetchHistory = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/history')
      if (response.ok) {
        const data = await response.json()
        setHistory(data)
      }
    } catch (err) {
      console.error("Erreur historique:", err)
    }
  }

  useEffect(() => {
    fetchHistory()
  }, [])

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!keyword.trim()) return

    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('http://127.0.0.1:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keyword }),
      })

      if (!response.ok) throw new Error("Erreur du serveur lors de l'analyse")

      const data = await response.json()
      setResult(data)
      fetchHistory()
    } catch (err) {
      setError(err.message)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="app-layout">
      {/* BARRE LATERALE */}
      <aside className="sidebar">
        <div className="sidebar-title">
          <ClipboardIcon /> HISTORIQUE
        </div>
        {history.length === 0 ? (
          <p style={{ fontSize: '0.9rem', color: '#64748b' }}>
            Vos dernieres recherches apparaitront ici.
          </p>
        ) : (
          history.map((item) => (
            <div 
              key={item.id} 
              className="history-item" 
              onClick={() => setResult(item)}
            >
              <div className="history-keyword">
                <SearchIcon />
                <span>{item.keyword}</span>
              </div>
              <span className="history-date">
                {new Date(item.created_at).toLocaleDateString('fr-FR')}
              </span>
            </div>
          ))
        )}
      </aside>

      {/* CONTENU PRINCIPAL */}
      <main className="main-content">
        <header>
          <div className="title-container">
            <SparkleIcon />
            <h1>Veille IA & Actualites</h1>
          </div>
          <p>Explorez les dernieres actualites et syntheses intelligentes avec Mistral. Entrez un mot-cle ou utilisez votre microphone pour commencer.</p>
        </header>

        <form onSubmit={handleSearch} className="search-form">
          <div className="input-row">
            <input
              type="text"
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              placeholder="Ex: Intelligence Artificielle, Technologie, Sante..."
              disabled={isLoading}
            />
            <button type="button" className="btn btn-mic" disabled={isLoading}>
              <MicIcon /> MICROPHONE
            </button>
          </div>

          <button type="submit" className="btn btn-synth" disabled={isLoading || !keyword.trim()}>
            <SparkleIcon /> {isLoading ? "GENERATION..." : "SYNTHETISER"}
          </button>
        </form>

        {error && (
          <div style={{ color: '#ef4444', marginTop: '2rem' }}>
            Erreur : {error}
          </div>
        )}

        {/* AFFICHAGE DES RESULTATS ET SOURCES */}
        {result && (
          <section className="results-section">
            <h2 style={{ marginBottom: '1.5rem', color: '#a855f7' }}>Synthese pour "{result.keyword}"</h2>
            
            <div className="markdown-body">
              <ReactMarkdown>{result.summary}</ReactMarkdown>
            </div>

            {/* Section des Sources Cliquables */}
            {Array.isArray(result.sources) && result.sources.length > 0 && (
              <div className="sources-section">
                <h3 className="sources-title">Sources consultees</h3>
                <div className="sources-list">
                  {result.sources.map((source, index) => (
                    <a
                      key={index}
                      href={source.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="source-link"
                    >
                      <LinkIcon />
                      {source.title.length > 35 ? source.title.substring(0, 35) + '...' : source.title}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  )
}

export default App