'use client';

import { useState, useRef, useEffect } from 'react';
import type { ChatMessage, OrchestrationResponse } from '@/lib/orchestrator/types';

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content:
        '🐦 **Hi! I\'m Mynah**, your intelligent student assistant for Project Tubbataha.\n\nI can help you with:\n- 📋 Enrollment status and eligibility\n- 📚 Curriculum progress\n- 💳 Balance and payments\n- 📊 Grades\n- And more!\n\nAsk me anything, or tap a suggestion below.',
      timestamp: new Date().toISOString(),
    },
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(scrollToBottom, [messages]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const res = await fetch('/api/orchestrate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      });

      const data: OrchestrationResponse = await res.json();

      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.response?.message || 'I\'m not sure how to help with that.',
        timestamp: new Date().toISOString(),
        composedResponse: data.response,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch {
      const errorMessage: ChatMessage = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: '⚠️ Sorry, I\'m having trouble connecting. Please make sure the Tandikan backend is running on port 8000.',
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(input);
    }
  };

  const suggestions = messages[messages.length - 1]?.composedResponse?.suggestions || [
    'When is enrollment?',
    'Can I enroll?',
    "What's my balance?",
    "What's my curriculum progress?",
  ];

  return (
    <div className="chat-container">
      {/* Header */}
      <div
        className="glass"
        style={{
          padding: '1rem 1.5rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
        }}
      >
        <div
          style={{
            width: '2rem',
            height: '2rem',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, var(--tubbataha-primary), var(--tubbataha-accent))',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '1rem',
          }}
        >
          🐦
        </div>
        <div>
          <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>Mynah Chat</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Agentic Orchestrator • Project Tubbataha
          </div>
        </div>
        {isLoading && (
          <div
            style={{
              marginLeft: 'auto',
              width: '0.5rem',
              height: '0.5rem',
              borderRadius: '50%',
              background: 'var(--tubbataha-primary)',
              animation: 'pulse-glow 1s ease-in-out infinite',
            }}
          />
        )}
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`chat-bubble ${
              msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-assistant'
            }`}
          >
            <div
              dangerouslySetInnerHTML={{
                __html: msg.content
                  .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                  .replace(/\n/g, '<br/>')
                  .replace(
                    /\|(.*?)\|/g,
                    '<span style="opacity:0.6">$1</span>',
                  ),
              }}
            />
          </div>
        ))}

        {isLoading && (
          <div className="chat-bubble chat-bubble-assistant">
            <div style={{ display: 'flex', gap: '0.375rem', alignItems: 'center' }}>
              <div className="typing-dot" style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--text-muted)', animation: 'pulse-glow 1s infinite 0ms' }} />
              <div className="typing-dot" style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--text-muted)', animation: 'pulse-glow 1s infinite 200ms' }} />
              <div className="typing-dot" style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--text-muted)', animation: 'pulse-glow 1s infinite 400ms' }} />
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <div
          style={{
            padding: '0.5rem 1.5rem',
            display: 'flex',
            flexWrap: 'wrap',
            gap: '0.5rem',
          }}
        >
          {suggestions.map((s, i) => (
            <button
              key={i}
              className="suggestion-chip"
              onClick={() => sendMessage(s)}
              disabled={isLoading}
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div className="chat-input-container">
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <input
            id="chat-input"
            className="chat-input"
            placeholder="Ask Mynah anything..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={isLoading}
          />
          <button
            className="btn btn-primary"
            onClick={() => sendMessage(input)}
            disabled={isLoading || !input.trim()}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
