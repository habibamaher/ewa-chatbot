import './Header.css'

export default function Header({ t, theme, toggleTheme, lang, toggleLang, onNewChat }) {
  return (
    <header className="header" role="banner">
      <div className="header-brand">
        <div className="header-logo" aria-hidden="true">
          <EwaLogo />
        </div>
        <div className="header-titles">
          <h1 className="header-name">{t.appName}</h1>
          <p className="header-sub">{t.appSubtitle}</p>
        </div>
      </div>

      <div className="header-actions">
        <button
          className="icon-btn"
          onClick={toggleLang}
          aria-label={`Switch to ${lang === 'en' ? 'Arabic' : 'English'}`}
          title={t.language}
        >
          <span className="lang-label">{t.language}</span>
        </button>

        <button
          className="icon-btn"
          onClick={toggleTheme}
          aria-label={theme === 'dark' ? t.lightMode : t.darkMode}
          title={theme === 'dark' ? t.lightMode : t.darkMode}
        >
          {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
        </button>

        <button
          className="icon-btn new-chat-btn"
          onClick={onNewChat}
          aria-label={t.newChat}
          title={t.newChat}
        >
          <PlusIcon />
          <span className="btn-label">{t.newChat}</span>
        </button>
      </div>
    </header>
  )
}

function EwaLogo() {
  return (
    <svg width="36" height="36" viewBox="0 0 36 36" fill="none" aria-hidden="true">
      <rect width="36" height="36" rx="10" fill="white" fillOpacity="0.15" />
      {/* Water drop */}
      <path d="M18 8 C18 8 12 15 12 20 C12 23.3 14.7 26 18 26 C21.3 26 24 23.3 24 20 C24 15 18 8 18 8Z" fill="white" fillOpacity="0.9" />
      {/* Lightning bolt */}
      <path d="M20 14 L16 20 L18.5 20 L17 26 L22 18 L19.5 18 Z" fill="#f5a623" />
    </svg>
  )
}

function SunIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <circle cx="12" cy="12" r="5"/>
      <line x1="12" y1="1" x2="12" y2="3"/>
      <line x1="12" y1="21" x2="12" y2="23"/>
      <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>
      <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
      <line x1="1" y1="12" x2="3" y2="12"/>
      <line x1="21" y1="12" x2="23" y2="12"/>
      <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>
      <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
    </svg>
  )
}

function MoonIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>
  )
}

function PlusIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
      <line x1="12" y1="5" x2="12" y2="19"/>
      <line x1="5" y1="12" x2="19" y2="12"/>
    </svg>
  )
}
