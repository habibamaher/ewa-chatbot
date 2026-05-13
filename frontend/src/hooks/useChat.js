import { useState, useCallback, useRef } from 'react'
import { v4 as uuidv4 } from 'uuid'

const API_URL = '/api/chat'

export function useChat(language) {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const sessionId = useRef(uuidv4())

  const sendMessage = useCallback(async (text) => {
    if (!text.trim() || loading) return

    const userMsg = { id: uuidv4(), role: 'user', content: text, timestamp: Date.now() }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)
    setError(null)

    // Build history for context (last 6 messages)
    const history = messages.slice(-6).map(m => ({
      role: m.role,
      content: m.content,
    }))

    try {
      const res = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          language,
          session_id: sessionId.current,
          history,
        }),
      })

      if (!res.ok) throw new Error(`HTTP ${res.status}`)

      const data = await res.json()
      const botMsg = {
        id: uuidv4(),
        role: 'assistant',
        content: data.answer,
        sources: data.sources || [],
        showRating: data.show_rating || false,
        timestamp: Date.now(),
      }
      setMessages(prev => [...prev, botMsg])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [messages, loading, language])

  const clearChat = useCallback(() => {
    setMessages([])
    setError(null)
    sessionId.current = uuidv4()
  }, [])

  return { messages, loading, error, sendMessage, clearChat }
}
