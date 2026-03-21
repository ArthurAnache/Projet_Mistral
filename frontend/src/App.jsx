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
const TrashIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
)
const CheckIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
)

function App() {
  const [keyword, setKeyword] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [history, setHistory] = useState([])
  const [isListening, setIsListening] = useState(false)
  const [hasMore, setHasMore] = useState(true)
  const [isCopied, setIsCopied] = useState(false)

  const fetchHistory = async (offset = 0, append = false) => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/history?limit=20&offset=${offset}`)
      if (response.ok) {
        const data = await response.json()
        if (data.length < 20) setHasMore(false)
        else setHasMore(true)
        
        if (append) setHistory(prev => [...prev, ...data])
        else setHistory(data)
      }
    } catch (err) {
      console.error("Erreur historique:", err)
    }
  }

  useEffect(() => {
    fetchHistory()
  }, [])

  const handleDeleteItem = async (e, id) => {
    e.stopPropagation(); // Empeche le clic de selectionner l'historique
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/history/${id}`, {
        method: 'DELETE',
      });
      if (response.ok) {
        setHistory(history.filter(item => item.id !== id));
        // Si l'element supprime est celui actuellement affiche, on vide l'ecran
        if (result && result.id === id) setResult(null);
      }
    } catch (err) {
      console.error("Erreur lors de la suppression :", err);
    }
  };

  const handleLoadMore = () => {
    fetchHistory(history.length, true)
  };

  const handleClearHistory = async () => {
    if (!window.confirm("Voulez-vous vraiment vider tout l'historique ?")) return;
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/history`, {
        method: 'DELETE',
      });
      if (response.ok) {
        setHistory([]);
        setResult(null);
        setHasMore(false);
      }
    } catch (err) {
      console.error("Erreur lors de la suppression totale :", err);
    }
  };

  const handleMicClick = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
      alert("Votre navigateur ne supporte pas la reconnaissance vocale.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'fr-FR';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setKeyword(transcript);
      // Lance la recherche automatiquement avec le texte transcrit
      executeSearch(transcript);
    };

    recognition.onerror = (event) => {
      console.error("Erreur de reconnaissance vocale :", event.error);
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognition.start();
  };

  const executeSearch = async (searchQuery) => {
    if (!searchQuery.trim()) return

    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('http://127.0.0.1:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keyword: searchQuery }),
      })

      if (!response.ok) throw new Error("Erreur du serveur lors de l'analyse")

      const data = await response.json()
      setResult(data)
      fetchHistory(0, false) // On rafraîchit l'historique depuis le début pour voir le nouveau
    } catch (err) {
      setError(err.message)
    } finally {
      setIsLoading(false)
    }
  }

  const handleCopy = async () => {
    if (result && result.summary) {
      try {
        await navigator.clipboard.writeText(result.summary);
        setIsCopied(true);
        setTimeout(() => setIsCopied(false), 2000); // Remet le bouton a l'etat normal apres 2s
      } catch (err) {
        console.error("Erreur lors de la copie :", err);
      }
    }
  };

  const handleSearch = (e) => {
    e.preventDefault()
    executeSearch(keyword)
  }

  return (
    <div className="app-layout">
      {/* BARRE LATERALE */}
      <aside className="sidebar">
        <div className="sidebar-title">
          <ClipboardIcon /> HISTORIQUE
        </div>
        <div className="history-list">
          {history.length === 0 ? (
            <p style={{ fontSize: '0.9rem', color: '#64748b' }}>
              Vos dernieres recherches apparaitront ici.
            </p>
          ) : (
            <>
              {history.map((item) => (
              <div 
                key={item.id} 
                className="history-item" 
                onClick={() => setResult(item)}
              >
                <div className="history-content">
                  <div className="history-keyword">
                    <SearchIcon />
                    <span>{item.keyword}</span>
                  </div>
                  <span className="history-date">
                    {new Date(item.created_at).toLocaleDateString('fr-FR')}
                  </span>
                </div>
                <button 
                  className="btn-delete-item"
                  onClick={(e) => handleDeleteItem(e, item.id)}
                  title="Supprimer cette recherche"
                >
                  <TrashIcon />
                </button>
              </div>
              ))}
              {hasMore && (
                <button className="btn-load-more" onClick={handleLoadMore}>
                  Voir plus
                </button>
              )}
            </>
          )}
        </div>

        {history.length > 0 && (
          <button className="btn-clear-history" onClick={handleClearHistory}>
            <TrashIcon /> VIDER L'HISTORIQUE
          </button>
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
            <button 
              type="button" 
              className={`btn btn-mic ${isListening ? 'listening' : ''}`} 
              disabled={isLoading || isListening}
              onClick={handleMicClick}
            >
              <MicIcon /> {isListening ? "ÉCOUTE..." : "MICROPHONE"}
            </button>
          </div>

          <button type="submit" className="btn btn-synth" disabled={isLoading || !keyword.trim()}>
            <SparkleIcon /> SYNTHETISER
          </button>
        </form>

        {error && (
          <div style={{ color: '#ef4444', marginTop: '2rem' }}>
            Erreur : {error}
          </div>
        )}

        {/* ANIMATION DE CHARGEMENT (SKELETON LOADERS) */}
        {isLoading && (
          <section className="results-section">
            {/* Faux Titre */}
            <div className="skeleton skeleton-title"></div>
            {/* Fausse Synthèse (lignes de texte) */}
            <div className="skeleton skeleton-text"></div>
            <div className="skeleton skeleton-text"></div>
            <div className="skeleton skeleton-text"></div>
            <div className="skeleton skeleton-text short" style={{ marginBottom: '2.5rem' }}></div>
            
            {/* Fausses Sources */}
            <div className="sources-section">
              <div className="skeleton skeleton-title short"></div>
              <div className="sources-list">
                <div className="skeleton skeleton-button"></div>
                <div className="skeleton skeleton-button"></div>
                <div className="skeleton skeleton-button"></div>
              </div>
            </div>
          </section>
        )}

        {/* AFFICHAGE DES RESULTATS ET SOURCES */}
        {!isLoading && result && (
          <section className="results-section">
            <div className="results-header">
              <h2 style={{ color: '#a855f7', margin: 0 }}>Synthese pour "{result.keyword}"</h2>
              <button className="btn-copy" onClick={handleCopy} title="Copier la synthese">
                {isCopied ? <CheckIcon /> : <ClipboardIcon />}
                {isCopied ? "Copié !" : "Copier"}
              </button>
            </div>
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