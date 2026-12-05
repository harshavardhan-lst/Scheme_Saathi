import { useEffect, useState } from 'react'
import PageWrapper from '../components/layout/PageWrapper'
import GovCard from '../components/ui/GovCard'
import ErrorBanner from '../components/ui/ErrorBanner'
import Spinner from '../components/ui/Spinner'
import { useLanguage } from '../context/LanguageContext'
import { getAdminAccess, uploadContentSource } from '../services/content'

export default function AdminIngestionPage() {
  const { t } = useLanguage()
  const [access, setAccess] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState(null)

  useEffect(() => {
    getAdminAccess()
      .then((response) => setAccess(response.data.is_admin))
      .catch((requestError) => setError(requestError.message))
      .finally(() => setLoading(false))
  }, [])

  async function handleSubmit(event) {
    event.preventDefault()
    const form = event.currentTarget
    setError('')
    setResult(null)
    setUploading(true)
    try {
      const formData = new FormData(form)
      const response = await uploadContentSource(formData)
      setResult(response.data)
      form.reset()
    } catch (requestError) {
      setError(requestError.message || 'Upload failed.')
    } finally {
      setUploading(false)
    }
  }

  if (loading) return <PageWrapper><div className="flex justify-center py-20"><Spinner size="lg" /></div></PageWrapper>

  return (
    <PageWrapper>
      <div className="mx-auto max-w-2xl">
        <h1 className="mb-2 text-2xl font-bold text-gov-text">{t('admin.title')}</h1>
        <p className="mb-6 text-sm text-gov-muted">{t('admin.description')}</p>
        <ErrorBanner message={error || (!access ? t('admin.accessDenied') : '')} />
        {access && (
          <GovCard className="p-6">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="form-label" htmlFor="source-title">Source title</label>
                <input className="form-input" id="source-title" name="title" required minLength={3} maxLength={500} />
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="form-label" htmlFor="source-type">Content type</label>
                  <select className="form-select" id="source-type" name="content_type" required>
                    <option value="scheme">Scheme</option>
                    <option value="notice">Government notice</option>
                    <option value="policy">Policy</option>
                    <option value="rights">Rights guide</option>
                  </select>
                </div>
                <div>
                  <label className="form-label" htmlFor="source-language">Source language</label>
                  <select className="form-select" id="source-language" name="source_language" required>
                    <option value="en">English</option>
                    <option value="hi">हिंदी</option>
                    <option value="te">తెలుగు</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="form-label" htmlFor="source-authority">Issuing authority</label>
                <input className="form-input" id="source-authority" name="issuing_authority" maxLength={300} />
              </div>
              <div>
                <label className="form-label" htmlFor="source-url">Official source URL (HTTPS)</label>
                <input className="form-input" id="source-url" name="official_url" type="url" maxLength={1000} />
              </div>
              <div>
                <label className="form-label" htmlFor="source-date">Publication date</label>
                <input className="form-input" id="source-date" name="publication_date" type="date" />
              </div>
              <div>
                <label className="form-label" htmlFor="source-file">PDF, TXT, or Markdown (max 10 MB)</label>
                <input className="form-input" id="source-file" name="file" type="file" accept=".pdf,.txt,.md,application/pdf,text/plain,text/markdown" required />
              </div>
              <label className="flex items-start gap-3 text-sm text-gov-text">
                <input className="mt-1 h-4 w-4 accent-primary-600" name="is_verified" type="checkbox" value="true" />
                <span>{t('admin.verify')}</span>
              </label>
              <button className="btn-primary min-h-[48px] w-full" type="submit" disabled={uploading}>
                {uploading ? <Spinner size="sm" /> : t('admin.upload')}
              </button>
            </form>
          </GovCard>
        )}
        {result && (
          <GovCard className="mt-4 p-4" role="status">
            <p className="font-semibold">{result.source.title}</p>
            <p className="text-sm text-gov-muted">{result.chunks_indexed} chunks indexed.</p>
          </GovCard>
        )}
      </div>
    </PageWrapper>
  )
}
