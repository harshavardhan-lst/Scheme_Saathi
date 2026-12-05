import { Link } from 'react-router-dom'
import { useState } from 'react'
import { Volume2, Square } from 'lucide-react'
import Logo from '../ui/Logo'
import SourceCard from '../content/SourceCard'
import { useLanguage } from '../../context/LanguageContext'

export default function ChatMessage({ message, onRetry }) {
  const { t } = useLanguage()
  const [speaking, setSpeaking] = useState(false)
  const isUser = message.role === 'user'

  const speechAvailable = typeof window !== 'undefined'
    && Boolean(window.speechSynthesis)
    && typeof window.SpeechSynthesisUtterance !== 'undefined'

  function toggleSpeech() {
    if (!speechAvailable) return
    if (speaking) {
      window.speechSynthesis.cancel()
      setSpeaking(false)
      return
    }
    window.speechSynthesis.cancel()
    const utterance = new window.SpeechSynthesisUtterance(message.content)
    utterance.lang = { en: 'en-IN', hi: 'hi-IN', te: 'te-IN' }[message.language] || 'en-IN'
    utterance.onend = () => setSpeaking(false)
    utterance.onerror = () => setSpeaking(false)
    setSpeaking(true)
    window.speechSynthesis.speak(utterance)
  }

  return (
    <div className={`flex gap-3 items-start ${isUser ? 'flex-row-reverse' : ''} animate-slide-up`}>
      {!isUser ? (
        <Logo size="sm" showText={false} className="shrink-0" />
      ) : (
        <div className="w-10 h-10 rounded-full bg-primary-600 flex items-center justify-center text-white text-xs font-semibold shrink-0">
          You
        </div>
      )}

      <div className={`max-w-[80%] rounded-card px-4 py-3 text-sm leading-relaxed ${
        isUser
          ? 'bg-primary-600 text-white'
          : 'gov-card text-gov-text'
      }`}>
        <p className="whitespace-pre-wrap">{message.content}</p>

        {!isUser && message.sources?.length > 0 && (
          <div className="mt-3 space-y-2" aria-label="Answer sources">
            {message.sources.map((source) => <SourceCard key={source.id} source={source} />)}
          </div>
        )}

        {!isUser && message.sources?.length === 0 && !message.retryText && (
          <p className="mt-2 text-xs text-gov-warning">{t('chat.noSources')}</p>
        )}

        {message.scheme_refs && message.scheme_refs.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {message.scheme_refs.map((id) => (
              <Link
                key={id}
                to={`/schemes/${id}`}
                className="text-xs text-primary-600 hover:text-primary-700 bg-blue-50 border border-blue-100 px-2.5 py-1 rounded-full transition-colors font-medium"
              >
                View Scheme →
              </Link>
            ))}
          </div>
        )}

        {!isUser && (
          <div className="mt-2 flex items-center gap-2">
            <button type="button" onClick={toggleSpeech} disabled={!speechAvailable} className="inline-flex items-center gap-1 text-xs text-primary-700 underline disabled:opacity-50" aria-label={speaking ? t('chat.stop') : t('chat.speak')} title={!speechAvailable ? 'Speech output is not supported in this browser.' : undefined}>
              {speaking ? <Square size={13} /> : <Volume2 size={13} />}
              {speaking ? t('chat.stop') : t('chat.speak')}
            </button>
            {message.retryText && onRetry && (
              <button type="button" onClick={() => onRetry(message.retryText)} className="text-xs text-primary-700 underline">
                {t('chat.retry')}
              </button>
            )}
          </div>
        )}

        <p className={`text-xs mt-2 ${isUser ? 'text-blue-100' : 'text-gov-muted'}`}>
          {new Date(message.timestamp || Date.now()).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>
    </div>
  )
}
