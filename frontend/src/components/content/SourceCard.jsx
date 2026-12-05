import { ExternalLink, ShieldCheck, ShieldAlert } from 'lucide-react'
import { useState } from 'react'
import { useLanguage } from '../../context/LanguageContext'
import { explainContentSource } from '../../services/content'

export default function SourceCard({ source }) {
  const { t, language } = useLanguage()
  const [mode, setMode] = useState('concise')
  const [explanation, setExplanation] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const url = source.url || source.official_url || source.source_url
  const verified = Boolean(source.is_verified ?? source.source_verified)
  const published = source.publication_date
    ? new Date(source.publication_date).toLocaleDateString(language === 'en' ? 'en-IN' : language === 'hi' ? 'hi-IN' : 'te-IN')
    : null
  const canExplain = source.content_type && source.content_type !== 'scheme'

  async function handleExplain() {
    setLoading(true)
    setError('')
    try {
      const response = await explainContentSource(source.id, language, mode)
      setExplanation(`${response.data.explanation}${response.data.truncated ? '\n\nOnly the first part of this document was summarized.' : ''}`)
    } catch (requestError) {
      setError(requestError.message || 'Could not explain this source.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <article className="rounded-card border border-gov-border bg-white p-3 text-left">
      <div className="flex flex-wrap items-center gap-2">
        <span className={`badge ${verified ? 'badge-green' : 'badge-orange'}`}>
          {verified ? <ShieldCheck size={12} aria-hidden="true" /> : <ShieldAlert size={12} aria-hidden="true" />}
          {verified ? t('source.verified') : t('source.unverified')}
        </span>
        {source.content_type && <span className="badge-gray">{source.content_type}</span>}
      </div>
      <h3 className="mt-2 text-sm font-semibold text-gov-text">{source.title}</h3>
      {source.issuing_authority && (
        <p className="mt-1 text-xs text-gov-muted">{t('source.authority')}: {source.issuing_authority}</p>
      )}
      {published && <p className="mt-1 text-xs text-gov-muted">{t('source.published')}: {published}</p>}
      {source.excerpt && <p className="mt-2 text-xs leading-relaxed text-gov-muted">{source.excerpt}</p>}
      {canExplain && (
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <label className="sr-only" htmlFor={`source-mode-${source.id}`}>Explanation detail</label>
          <select id={`source-mode-${source.id}`} className="form-select py-1 text-xs" value={mode} onChange={(event) => setMode(event.target.value)}>
            <option value="concise">{t('chat.concise')}</option>
            <option value="detailed">{t('chat.detailed')}</option>
          </select>
          <button type="button" className="btn-secondary min-h-[36px] py-1 text-xs" onClick={handleExplain} disabled={loading}>
            {loading ? '…' : t('source.explain')}
          </button>
        </div>
      )}
      {error && <p className="mt-2 text-xs text-gov-danger" role="alert">{error}</p>}
      {explanation && <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-gov-text">{explanation}</p>}
      {url && (
        <a href={url} target="_blank" rel="noopener noreferrer" className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-primary-700 underline">
          {t('source.open')} <ExternalLink size={12} aria-hidden="true" />
        </a>
      )}
    </article>
  )
}
