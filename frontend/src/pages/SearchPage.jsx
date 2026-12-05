import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import PageWrapper from '../components/layout/PageWrapper'
import SearchBar from '../components/search/SearchBar'
import SearchFilters from '../components/search/SearchFilters'
import SchemeGrid from '../components/scheme/SchemeGrid'
import ErrorBanner from '../components/ui/ErrorBanner'
import { getSchemes } from '../services/schemes'
import { getRecentNotices, searchContent } from '../services/content'
import { Search } from 'lucide-react'
import SourceCard from '../components/content/SourceCard'
import SafetyNotice from '../components/ui/SafetyNotice'
import { useLanguage } from '../context/LanguageContext'

export default function SearchPage() {
  const { t } = useLanguage()
  const [query, setQuery] = useState('')
  const [filters, setFilters] = useState({ state: '', category: '', occupation: '' })
  const [schemes, setSchemes] = useState([])
  const [sources, setSources] = useState([])
  const [recentNotices, setRecentNotices] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searched, setSearched] = useState(false)
  const [meta, setMeta] = useState(null)

  useEffect(() => {
    getRecentNotices()
      .then((response) => setRecentNotices(response.data))
      .catch(() => setRecentNotices([]))
  }, [])

  async function handleSearch(e) {
    e?.preventDefault()
    if (!query.trim() && !filters.state && !filters.category && !filters.occupation) return
    setLoading(true)
    setError('')
    setSearched(true)
    try {
      const params = { q: query || undefined, page: 1, page_size: 20 }
      if (filters.state) params.state = filters.state
      if (filters.category) params.category = filters.category
      if (filters.occupation) params.occupation = filters.occupation
      const contentRequest = query.trim()
        ? searchContent({ q: query.trim(), limit: 20 })
        : Promise.resolve({ data: { data: [] } })
      const [schemeResponse, contentResponse] = await Promise.all([
        getSchemes(params),
        contentRequest,
      ])
      setSchemes(schemeResponse.data.data)
      setSources(contentResponse.data.data)
      setMeta(schemeResponse.data.meta)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <PageWrapper>
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-10 h-10 rounded-card bg-blue-50 border border-blue-100 flex items-center justify-center">
            <Search size={20} className="text-primary-600" />
          </div>
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-gov-text">{t('search.title')}</h1>
            <p className="text-gov-muted text-sm">{t('search.description')}</p>
          </div>
        </div>
      </div>

      <div className="mb-6">
        <SafetyNotice />
      </div>

      <div className="mb-6 max-w-3xl">
        <SearchBar
          value={query}
          onChange={setQuery}
          onSubmit={handleSearch}
          placeholder={t('search.placeholder')}
        />
      </div>

      <div className="mb-8">
        <SearchFilters filters={filters} onChange={setFilters} />
      </div>

      <ErrorBanner message={error} />

      {query.trim() && (
        <div className="mb-5">
          <Link to={`/chat?q=${encodeURIComponent(query)}`} className="btn-secondary min-h-[44px]">
            {t('search.ask')}
          </Link>
        </div>
      )}

      {meta && (
        <p className="text-gov-muted text-sm mb-4">
          Found {meta.total} result{meta.total !== 1 ? 's' : ''}{query ? ` for "${query}"` : ''}
        </p>
      )}

      <SchemeGrid
        schemes={schemes}
        loading={loading}
        emptyMessage={searched ? `No schemes found. Try different keywords or filters.` : 'Enter a keyword or select filters to search schemes.'}
      />

      {(sources.length > 0 || searched) && (
        <section className="mt-8" aria-labelledby="content-results-heading">
          <h2 id="content-results-heading" className="mb-3 text-lg font-semibold text-gov-text">{t('search.notices')}</h2>
          {sources.length > 0 ? (
            <div className="grid gap-3 sm:grid-cols-2">
              {sources.map((source) => <SourceCard key={source.id} source={source} />)}
            </div>
          ) : <p className="text-sm text-gov-muted">{t('source.none')}</p>}
        </section>
      )}

      {!searched && recentNotices.length > 0 && (
        <section className="mt-10" aria-labelledby="recent-notices-heading">
          <h2 id="recent-notices-heading" className="mb-3 text-lg font-semibold text-gov-text">{t('home.notices')}</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            {recentNotices.map((source) => <SourceCard key={source.id} source={source} />)}
          </div>
        </section>
      )}
    </PageWrapper>
  )
}
