import { useState, useEffect } from 'react'
import { useTheme } from './hooks/useTheme'
import { useChat } from './hooks/useChat'
import Header from './components/Header'
import ChatWindow from './components/ChatWindow'
import ChatInput from './components/ChatInput'
import WelcomeScreen from './components/WelcomeScreen'
import en from './i18n/en.json'
import ar from './i18n/ar.json'
import './styles/App.css'

export default function App() {
  const { theme, toggleTheme } = useTheme()
  const [lang, setLang] = useState('en')
  const t = lang === 'ar' ? ar : en
  const { messages, loading, error, sendMessage, clearChat } = useChat(lang)

  const toggleLang = () => {
    setLang(l => l === 'en' ? 'ar' : 'en')
  }

  useEffect(() => {
    document.documentElement.lang = lang
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr'
  }, [lang])

  return (
    <div className="app-layout" data-lang={lang}>
      <Header
        t={t}
        theme={theme}
        toggleTheme={toggleTheme}
        lang={lang}
        toggleLang={toggleLang}
        onNewChat={clearChat}
      />
      <main className="app-main" role="main">
        <div className="chat-container">
          {messages.length === 0 ? (
            <WelcomeScreen t={t} onSuggestion={sendMessage} />
          ) : (
            <ChatWindow messages={messages} loading={loading} t={t} lang={lang} />
          )}
        </div>
      </main>
      <footer className="app-footer" role="contentinfo">
        <ChatInput
          onSend={sendMessage}
          loading={loading}
          error={error}
          t={t}
          lang={lang}
        />
        <p className="powered-by" aria-label={t.poweredBy}>{t.poweredBy}</p>
      </footer>
    </div>
  )
}
