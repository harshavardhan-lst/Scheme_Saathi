import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import ChatWindow from '../components/chat/ChatWindow'
import ChatInput from '../components/chat/ChatInput'
import { getChatHistory, sendMessage } from '../services/chat'
import Logo from '../components/ui/Logo'
import GovCard from '../components/ui/GovCard'
import { Shield, HelpCircle } from 'lucide-react'
import SafetyNotice from '../components/ui/SafetyNotice'
import ErrorBanner from '../components/ui/ErrorBanner'
import Spinner from '../components/ui/Spinner'
import { useLanguage } from '../context/LanguageContext'

const suggestedQuestions = {
  en: ['What schemes are available for farmers?', 'Am I eligible?', 'What documents do I need?', 'What are my rights?'],
  hi: ['किसानों के लिए कौन सी योजनाएं हैं?', 'क्या मैं पात्र हूं?', 'मुझे कौन से दस्तावेज़ चाहिए?', 'मेरे अधिकार क्या हैं?'],
  te: ['రైతులకు ఏ పథకాలు ఉన్నాయి?', 'నేను అర్హుడినా?', 'ఏ పత్రాలు కావాలి?', 'నా హక్కులు ఏమిటి?'],
}

export default function ChatPage() {
  const { language, t } = useLanguage()
  const [searchParams] = useSearchParams()
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [historyLoading, setHistoryLoading] = useState(true)
  const [historyError, setHistoryError] = useState('')
  const [mode, setMode] = useState('concise')

  async function loadHistory() {
    setHistoryLoading(true)
    setHistoryError('')
    try {
      const response = await getChatHistory()
      const historyMessages = response.data.flatMap((item) => ([
        { id: `${item.id}-question`, role: 'user', content: item.question, timestamp: item.timestamp },
        {
          id: `${item.id}-answer`,
          role: 'ai',
          content: item.answer,
          scheme_refs: item.scheme_refs,
          sources: item.sources,
          language: item.language,
          timestamp: item.timestamp,
        },
      ]))
      setMessages(historyMessages)
    } catch (error) {
      setHistoryError(error.message || 'Could not load conversation history.')
    } finally {
      setHistoryLoading(false)
    }
  }

  useEffect(() => { loadHistory() }, [])

  async function handleSend(text) {
    const userMsg = { role: 'user', content: text, timestamp: new Date() }
    setMessages((prev) => [...prev, userMsg])
    setLoading(true)
    try {
      const res = await sendMessage(text, { language, mode })
      const { answer, scheme_refs, sources, language: answerLanguage } = res.data
      const aiMsg = { role: 'ai', content: answer, scheme_refs, sources, language: answerLanguage, timestamp: new Date() }
      setMessages((prev) => [...prev, aiMsg])
    } catch (err) {
      const errMsg = {
        role: 'ai',
        content: `${err.message || 'Service is currently unavailable. Please try again.'}`,
        retryText: text,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errMsg])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col min-h-[calc(100vh-4rem)] bg-gov-bg">
      <div className="bg-white border-b border-gov-border px-4 py-4">
        <div className="max-w-3xl mx-auto flex items-center gap-4">
          <Logo size="sm" showText={false} />
          <div className="flex-1">
            <p className="font-semibold text-gov-text text-sm">{t('chat.pageTitle')}</p>
            <p className="text-gov-muted text-xs">{t('chat.pageSubtitle')}</p>
          </div>
          <div className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-green-50 border border-green-100">
            <div className="w-2 h-2 rounded-full bg-gov-success" />
            <span className="text-gov-success text-xs font-medium">Available</span>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-hidden max-w-3xl w-full mx-auto flex flex-col px-4">
        <div className="mt-3"><SafetyNotice /></div>
        {historyLoading && <div className="flex justify-center py-4"><Spinner size="sm" /></div>}
        {historyError && (
          <div className="mt-3">
            <ErrorBanner message={historyError} />
            <button type="button" className="mt-2 text-sm text-primary-700 underline" onClick={loadHistory}>{t('chat.retry')}</button>
          </div>
        )}
        {messages.length === 0 && !loading && !historyLoading && (
          <div className="py-8 space-y-6 animate-fade-in">
            <GovCard className="p-6 text-center">
              <div className="w-14 h-14 rounded-card bg-blue-50 border border-blue-100 flex items-center justify-center mx-auto mb-4">
                <HelpCircle size={28} className="text-primary-600" />
              </div>
              <h2 className="font-semibold text-gov-text mb-2">{t('chat.emptyTitle')}</h2>
              <p className="text-sm text-gov-muted mb-4 leading-relaxed">{t('chat.emptyDescription')}</p>
              <div className="flex items-center justify-center gap-2 text-xs text-gov-muted">
                <Shield size={14} className="text-gov-success" />
                <span>{t('chat.sourcesStatus')}</span>
              </div>
            </GovCard>

            <div>
              <p className="text-xs font-medium text-gov-muted mb-3 uppercase tracking-wide">{t('chat.suggested')}</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {(suggestedQuestions[language] || suggestedQuestions.en).map((q) => (
                  <button
                    key={q}
                    onClick={() => handleSend(q)}
                    disabled={loading}
                    className="text-left p-3 rounded-card bg-white border border-gov-border text-sm text-gov-text hover:border-primary-300 hover:bg-blue-50 transition-colors min-h-[48px]"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        <ChatWindow messages={messages} loading={loading} onRetry={handleSend} />
        <ChatInput
          onSend={handleSend}
          disabled={loading || historyLoading}
          language={language}
          mode={mode}
          onModeChange={setMode}
          initialText={searchParams.get('q') || ''}
        />
      </div>
    </div>
  )
}
