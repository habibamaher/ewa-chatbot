import { BotAvatar } from './WelcomeScreen'
import './TypingIndicator.css'

export default function TypingIndicator({ t }) {
  return (
    <div className="typing-row" role="status" aria-live="polite" aria-label={t.thinking}>
      <div className="bot-avatar" aria-hidden="true">
        <BotAvatar size={32} />
      </div>
      <div className="typing-bubble">
        <span className="dot" style={{ animationDelay: '0ms' }} />
        <span className="dot" style={{ animationDelay: '160ms' }} />
        <span className="dot" style={{ animationDelay: '320ms' }} />
        <span className="typing-label" aria-hidden="true">{t.thinking}</span>
      </div>
    </div>
  )
}
