import './WelcomeScreen.css'

export default function WelcomeScreen({ t, onSuggestion }) {
  return (
    <div className="welcome" role="region" aria-label={t.welcomeTitle}>
      <div className="welcome-bot" aria-hidden="true">
        <BotAvatar size={80} />
        <div className="welcome-glow" />
      </div>

      <div className="welcome-text">
        <h2 className="welcome-title">{t.welcomeTitle}</h2>
        <p className="welcome-subtitle">{t.welcomeSubtitle}</p>
      </div>

      <div className="welcome-contact" aria-label={t.contact}>
        <PhoneIcon />
        <span>{t.contact}</span>
      </div>

      <div className="suggestions" role="list" aria-label="Suggested questions">
        {t.suggestions.map((s, i) => (
          <button
            key={i}
            className="suggestion-chip"
            onClick={() => onSuggestion(s)}
            role="listitem"
            aria-label={`Ask: ${s}`}
            style={{ animationDelay: `${i * 80}ms` }}
          >
            <span className="chip-icon" aria-hidden="true">💬</span>
            <span>{s}</span>
          </button>
        ))}
      </div>
    </div>
  )
}

export function BotAvatar({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 80 80" fill="none" aria-hidden="true">
      {/* Outer circle */}
      <circle cx="40" cy="40" r="38" fill="url(#botGrad)" />
      {/* Face */}
      <circle cx="40" cy="40" r="28" fill="white" fillOpacity="0.12" />
      {/* Eyes */}
      <rect x="27" y="32" width="8" height="8" rx="4" fill="white" />
      <rect x="45" y="32" width="8" height="8" rx="4" fill="white" />
      {/* Eye shine */}
      <circle cx="30" cy="34" r="2" fill="var(--accent)" />
      <circle cx="48" cy="34" r="2" fill="var(--accent)" />
      {/* Smile */}
      <path d="M30 50 Q40 58 50 50" stroke="white" strokeWidth="2.5" strokeLinecap="round" fill="none" />
      {/* Antenna */}
      <line x1="40" y1="2" x2="40" y2="12" stroke="white" strokeWidth="2" strokeLinecap="round" />
      <circle cx="40" cy="2" r="3" fill="var(--accent-energy)" />
      {/* Water drop on body */}
      <path d="M36 56 C36 56 33 61 33 63 C33 65.2 34.3 67 36 67 C37.7 67 39 65.2 39 63 C39 61 36 56 36 56Z" fill="#00c2e0" fillOpacity="0.7" />
      {/* Bolt on body */}
      <path d="M43 56 L41 61 L43 61 L41 67 L46 60 L44 60 Z" fill="#f5a623" fillOpacity="0.9" />

      <defs>
        <radialGradient id="botGrad" cx="40%" cy="35%" r="60%">
          <stop offset="0%" stopColor="#0072bc" />
          <stop offset="100%" stopColor="#003d70" />
        </radialGradient>
      </defs>
    </svg>
  )
}

function PhoneIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07A19.5 19.5 0 0 1 4.69 12 19.79 19.79 0 0 1 1.61 3.41 2 2 0 0 1 3.6 1.22h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L7.91 8.81a16 16 0 0 0 6.29 6.29l.95-.95a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>
    </svg>
  )
}
