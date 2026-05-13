import { useEffect, useRef } from 'react'
import MessageBubble from './MessageBubble'
import TypingIndicator from './TypingIndicator'
import './ChatWindow.css'

export default function ChatWindow({ messages, loading, t, lang }) {
  const bottomRef = useRef(null)
  const containerRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  return (
    <div
      className="chat-window"
      ref={containerRef}
      role="log"
      aria-live="polite"
      aria-label="Chat messages"
    >
      <div className="messages-list">
        {messages.map((msg, i) => (
          <MessageBubble
            key={msg.id}
            message={msg}
            t={t}
            lang={lang}
            isLast={i === messages.length - 1}
          />
        ))}
        {loading && <TypingIndicator t={t} />}
        <div ref={bottomRef} aria-hidden="true" />
      </div>
    </div>
  )
}
