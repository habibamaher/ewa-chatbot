import { useState, useRef, useEffect } from 'react'
import './ChatInput.css'

export default function ChatInput({ onSend, loading, error, t, lang }) {
  const [text, setText] = useState('')
  const textareaRef = useRef(null)

  const handleSend = () => {
    const trimmed = text.trim()
    if (!trimmed || loading) return
    onSend(trimmed)
    setText('')
    textareaRef.current?.focus()
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  // Auto-resize textarea
  useEffect(() => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 120) + 'px'
  }, [text])

  const canSend = text.trim().length > 0 && !loading

  return (
    <div className="input-area" role="form" aria-label="Message input">
      {error && (
        <div className="error-banner" role="alert" aria-live="assertive">
          <ErrorIcon />
          <span>{t.errorMessage}</span>
        </div>
      )}

      <div className={`input-row ${loading ? 'loading' : ''}`}>
        <label htmlFor="chat-input" className="sr-only">{t.placeholder}</label>
        <textarea
          id="chat-input"
          ref={textareaRef}
          className="chat-textarea"
          value={text}
          onChange={e => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={t.placeholder}
          rows={1}
          disabled={loading}
          aria-disabled={loading}
          aria-label={t.placeholder}
          dir={lang === 'ar' ? 'rtl' : 'ltr'}
          maxLength={2000}
        />

        <button
          className={`send-btn ${canSend ? 'active' : ''}`}
          onClick={handleSend}
          disabled={!canSend}
          aria-label={t.send}
          title={t.send}
        >
          {loading ? <SpinnerIcon /> : <SendIcon rtl={lang === 'ar'} />}
        </button>
      </div>
    </div>
  )
}

function SendIcon({ rtl }) {
  return (
    <svg
      width="18" height="18" viewBox="0 0 24 24" fill="none"
      stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"
      style={{ transform: rtl ? 'rotate(180deg)' : 'none' }}
    >
      <line x1="22" y1="2" x2="11" y2="13"/>
      <polygon points="22,2 15,22 11,13 2,9"/>
    </svg>
  )
}

function SpinnerIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"
      style={{ animation: 'spin 0.8s linear infinite' }}>
      <path d="M21 12a9 9 0 1 1-6.219-8.56"/>
    </svg>
  )
}

function ErrorIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <circle cx="12" cy="12" r="10"/>
      <line x1="12" y1="8" x2="12" y2="12"/>
      <line x1="12" y1="16" x2="12.01" y2="16"/>
    </svg>
  )
}
