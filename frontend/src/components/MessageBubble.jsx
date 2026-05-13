import { useState } from 'react'
import { BotAvatar } from './WelcomeScreen'
import './MessageBubble.css'

export default function MessageBubble({ message, t, lang, isLast }) {
  const [sourcesOpen, setSourcesOpen] = useState(false)
  const [rating, setRating] = useState(0)
  const [hovered, setHovered] = useState(0)
  const [submitted, setSubmitted] = useState(false)
  const isUser = message.role === 'user'
  const hasSources = message.sources && message.sources.length > 0

  const time = new Date(message.timestamp).toLocaleTimeString(
    lang === 'ar' ? 'ar-BH' : 'en-GB',
    { hour: '2-digit', minute: '2-digit' }
  )

  return (
    <div
      className={`message-row ${isUser ? 'user' : 'bot'} ${isLast ? 'last' : ''}`}
      role="article"
      aria-label={`${isUser ? 'You' : 'EWA Assistant'}: ${message.content}`}
    >
      {!isUser && (
        <div className="bot-avatar" aria-hidden="true">
          <BotAvatar size={32} />
        </div>
      )}

      <div className="bubble-stack">
        <div className={`bubble ${isUser ? 'bubble-user' : 'bubble-bot'}`}>
          <div className="bubble-content">
            {formatContent(message.content)}
          </div>
          <span className="bubble-time" aria-label={`Sent at ${time}`}>{time}</span>
        </div>

        {hasSources && (
          <div className="sources-section">
            <button
              className="sources-toggle"
              onClick={() => setSourcesOpen(o => !o)}
              aria-expanded={sourcesOpen}
              aria-controls={`sources-${message.id}`}
            >
              <LinkIcon />
              <span>{t.sources} ({message.sources.length})</span>
              <ChevronIcon open={sourcesOpen} />
            </button>

            {sourcesOpen && (
              <div
                id={`sources-${message.id}`}
                className="sources-list"
                role="list"
                aria-label="Reference sources"
              >
                {message.sources.map((src, i) => (
                  <a
                    key={i}
                    href={src.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="source-item"
                    role="listitem"
                    aria-label={`Source: ${src.title}`}
                  >
                    <span className="source-icon" aria-hidden="true">🔗</span>
                    <div className="source-info">
                      <span className="source-title">{src.title}</span>
                      <span className="source-url">{src.url}</span>
                    </div>
                    <ExternalIcon />
                  </a>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {message.showRating && (
        <div className="rating-section">
          {submitted ? (
            <p className="rating-thanks">{lang === 'ar' ? 'شكراً على تقييمك!' : 'Thank you for your feedback!'}</p>
          ) : (
            <>
              <p className="rating-label">{lang === 'ar' ? 'كيف تقيّم هذه المحادثة؟' : 'How would you rate this conversation?'}</p>
              <div className="rating-stars">
                {[1, 2, 3, 4, 5].map(star => (
                  <button
                    key={star}
                    className={`star-btn ${star <= (hovered || rating) ? 'active' : ''}`}
                    onMouseEnter={() => setHovered(star)}
                    onMouseLeave={() => setHovered(0)}
                    onClick={() => { setRating(star); setSubmitted(true) }}
                    aria-label={`Rate ${star} out of 5`}
                  >★</button>
                ))}
              </div>
            </>
          )}
        </div>
      )}

      {isUser && <div className="user-avatar" aria-hidden="true">👤</div>}
    </div>
  )
}

function formatContent(text) {
  // Simple formatting: bold, lists
  const lines = text.split('\n')
  return (
    <div className="formatted-text">
      {lines.map((line, i) => {
        if (!line.trim()) return <br key={i} />
        if (line.startsWith('**') && line.endsWith('**')) {
          return <strong key={i}>{line.slice(2, -2)}</strong>
        }
        if (line.match(/^[-•]\s/)) {
          return <div key={i} className="list-item">• {line.slice(2)}</div>
        }
        if (line.match(/^\d+\.\s/)) {
          return <div key={i} className="list-item">{line}</div>
        }
        return <p key={i}>{line}</p>
      })}
    </div>
  )
}

function LinkIcon() {
  return (
    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
      <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
    </svg>
  )
}

function ExternalIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" style={{ flexShrink: 0 }}>
      <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
      <polyline points="15,3 21,3 21,9"/>
      <line x1="10" y1="14" x2="21" y2="3"/>
    </svg>
  )
}

function ChevronIcon({ open }) {
  return (
    <svg
      width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
      strokeLinecap="round"
      style={{ transform: open ? 'rotate(180deg)' : 'rotate(0)', transition: 'transform 200ms' }}
    >
      <polyline points="6 9 12 15 18 9"/>
    </svg>
  )
}
