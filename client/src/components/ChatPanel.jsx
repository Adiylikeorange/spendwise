import { useState, useRef, useEffect } from 'react'
import { FiSend, FiMessageCircle, FiTrash2 } from 'react-icons/fi'
import { chatAPI } from '../api'

const SUGGESTIONS = [
  "How much did I spend this month?",
  "Where am I overspending?",
  "Compare this month vs last month",
  "How can I save more?",
]

function ChatPanel() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hello! 👋 I'm your AI financial assistant. Ask me about your spending, savings, or budget!" }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const chatEndRef = useRef(null)

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Load existing chat history
  useEffect(() => {
    const loadHistory = async () => {
      try {
        const data = await chatAPI.history()
        if (data.messages?.length > 0) {
          setMessages(data.messages.map(m => ({
            role: m.role === 'user' ? 'user' : 'assistant',
            content: m.content,
          })))
        }
      } catch {
        // No history, keep default welcome
      }
    }
    loadHistory()
  }, [])

  const sendMessage = async (msg) => {
    const text = msg || input.trim()
    if (!text || loading) return

    setMessages(prev => [...prev, { role: 'user', content: text }])
    setInput('')
    setLoading(true)

    try {
      const data = await chatAPI.send(text)
      setMessages(prev => [...prev, { role: 'assistant', content: data.reply }])
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, something went wrong. Try again!' }])
    } finally {
      setLoading(false)
    }
  }

  const clearChat = async () => {
    try {
      await chatAPI.clear()
      setMessages([
        { role: 'assistant', content: "Chat cleared! 🧹 How can I help you?" }
      ])
    } catch {
      // ignore
    }
  }

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <div className="chat-header-left">
          <FiMessageCircle />
          <h3>AI Assistant</h3>
        </div>
        <button className="chat-clear-btn" onClick={clearChat} title="Clear chat">
          <FiTrash2 />
        </button>
      </div>

      <div className="chat-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`chat-bubble ${msg.role === 'user' ? 'user' : 'ai'}`}>
            {msg.role !== 'user' && <span className="chat-avatar">🤖</span>}
            <p>{msg.content}</p>
          </div>
        ))}
        {loading && (
          <div className="chat-bubble ai">
            <span className="chat-avatar">🤖</span>
            <div className="typing-indicator"><span></span><span></span><span></span></div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Suggestion chips */}
      {messages.length <= 2 && (
        <div className="chat-suggestions">
          {SUGGESTIONS.map((s, i) => (
            <button key={i} className="suggestion-chip" onClick={() => sendMessage(s)}>
              {s}
            </button>
          ))}
        </div>
      )}

      <form className="chat-input-form" onSubmit={(e) => { e.preventDefault(); sendMessage() }}>
        <input
          type="text"
          className="chat-input"
          placeholder="Ask about your spending..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button type="submit" className="btn btn-send" disabled={loading || !input.trim()}>
          <FiSend />
        </button>
      </form>
    </div>
  )
}

export default ChatPanel
