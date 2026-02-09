'use client'

import { ChatMessage as ChatMessageType } from '@/types/chat'
import { User, Bot } from 'lucide-react'

interface ChatMessageProps {
  message: ChatMessageType
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'} mb-6`}>
      {!isUser && (
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-primary flex items-center justify-center shadow-md">
          <Bot className="w-5 h-5 text-cream" />
        </div>
      )}

      <div
        className={`max-w-[75%] rounded-2xl px-5 py-3 shadow-sm ${
          isUser
            ? 'bg-primary text-cream'
            : 'bg-cream/10 dark:bg-cream/5 text-neutral dark:text-cream border border-neutral/10 dark:border-cream/10'
        }`}
      >
        <p className="whitespace-pre-wrap break-words leading-relaxed">{message.content}</p>
        <p className={`text-xs mt-2 ${isUser ? 'text-cream/70' : 'text-neutral/50 dark:text-cream/50'}`}>
          {new Date(message.created_at).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </p>
      </div>

      {isUser && (
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-neutral dark:bg-cream flex items-center justify-center shadow-md">
          <User className="w-5 h-5 text-cream dark:text-neutral" />
        </div>
      )}
    </div>
  )
}
