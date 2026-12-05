import { useRef, useState } from 'react'
import { Mic, MicOff, Send } from 'lucide-react'
import { useLanguage } from '../../context/LanguageContext'

export default function ChatInput({ onSend, disabled, language, mode, onModeChange, initialText = '' }) {
  const { t } = useLanguage()
  const [text, setText] = useState(initialText)
  const [listening, setListening] = useState(false)
  const [voiceError, setVoiceError] = useState('')
  const recognitionRef = useRef(null)

  function handleSubmit(e) {
    e.preventDefault()
    if (!text.trim() || disabled) return
    onSend(text.trim())
    setText('')
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  function toggleVoiceInput() {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!Recognition) {
      setVoiceError(t('chat.micUnavailable'))
      return
    }
    if (listening) {
      recognitionRef.current?.stop()
      return
    }

    setVoiceError('')
    const recognition = new Recognition()
    recognition.lang = { en: 'en-IN', hi: 'hi-IN', te: 'te-IN' }[language] || 'en-IN'
    recognition.interimResults = false
    recognition.maxAlternatives = 1
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript
      if (transcript) setText((previous) => `${previous}${previous ? ' ' : ''}${transcript}`)
    }
    recognition.onerror = (event) => {
      const message = event.error === 'not-allowed' || event.error === 'service-not-allowed'
        ? 'Microphone permission was denied. Allow microphone access in browser settings.'
        : `Voice input failed: ${event.error}`
      setVoiceError(message)
    }
    recognition.onend = () => setListening(false)
    recognitionRef.current = recognition
    try {
      recognition.start()
      setListening(true)
    } catch (error) {
      setVoiceError(error.message || 'Could not start voice input.')
    }
  }

  return (
    <div className="sticky bottom-0 border-t border-gov-border bg-gov-bg py-3">
      <div className="mb-2 flex justify-end">
        <label className="flex items-center gap-2 text-xs text-gov-muted" htmlFor="chat-answer-mode">
          <span>{mode === 'detailed' ? t('chat.detailed') : t('chat.concise')}</span>
          <select id="chat-answer-mode" value={mode} onChange={(event) => onModeChange(event.target.value)} className="form-select py-1 text-xs">
            <option value="concise">{t('chat.concise')}</option>
            <option value="detailed">{t('chat.detailed')}</option>
          </select>
        </label>
      </div>
      <form onSubmit={handleSubmit} className="flex gap-2 items-end">
        <label htmlFor="chat-input" className="sr-only">Type your question</label>
        <textarea
          id="chat-input"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={t('chat.placeholder')}
          disabled={disabled}
          rows={1}
          className="form-input flex-1 resize-none overflow-hidden max-h-32 min-h-[48px]"
          style={{ height: 'auto' }}
          onInput={(e) => { e.target.style.height = 'auto'; e.target.style.height = e.target.scrollHeight + 'px' }}
        />
        <button
          type="button"
          onClick={toggleVoiceInput}
          disabled={disabled}
          className={`btn-secondary shrink-0 p-3 min-h-[48px] min-w-[48px] ${listening ? 'border-red-300 text-gov-danger' : ''}`}
          aria-label={listening ? 'Stop voice input' : t('chat.mic')}
          aria-pressed={listening}
          title={t('chat.mic')}
        >
          {listening ? <MicOff size={18} /> : <Mic size={18} />}
        </button>
        <button
          type="submit"
          id="chat-send-btn"
          disabled={!text.trim() || disabled}
          className="btn-primary p-3 rounded-card shrink-0 min-h-[48px] min-w-[48px]"
          aria-label="Send message"
        >
          <Send size={18} />
        </button>
      </form>
      {voiceError && <p className="mt-2 text-xs text-gov-danger" role="alert">{voiceError}</p>}
    </div>
  )
}
