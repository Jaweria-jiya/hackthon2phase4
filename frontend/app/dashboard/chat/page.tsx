'use client'

import { useState, useEffect, useRef } from 'react'
import { useRouter } from 'next/navigation'
import { ChatMessage as ChatMessageType } from '@/types/chat'
import { sendChatMessage } from '@/lib/api/chat'
import ChatMessage from '@/components/chat/ChatMessage'
import ChatInput from '@/components/chat/ChatInput'
import { toast } from 'sonner'
import { Plus, List } from 'lucide-react'

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessageType[]>([])
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const router = useRouter()

  // Get user ID from localStorage (set during login)
  const getUserId = () => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('user_id')
    }
    return null
  }

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSendMessage = async (message: string) => {
    const userId = getUserId()

    if (!userId) {
      toast.error('User not authenticated')
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      // Send message to backend
      const response = await sendChatMessage(userId, {
        message,
        conversation_id: conversationId || undefined,
      })

      // Update conversation ID if this is a new conversation
      if (!conversationId) {
        setConversationId(response.conversation_id)
      }

      // Add both user and assistant messages to the list
      setMessages((prev) => [
        ...prev,
        response.user_message,
        response.assistant_message,
      ])

      // CRITICAL: Trigger task list refresh when chatbot performs task actions
      const assistantContent = response.assistant_message.content.toLowerCase()
      const taskActionKeywords = ['created', 'deleted', 'completed', 'marked', 'updated', 'removed']
      const hasTaskAction = taskActionKeywords.some(keyword => assistantContent.includes(keyword))

      if (hasTaskAction) {
        localStorage.setItem('tasks_last_updated', Date.now().toString())
        window.dispatchEvent(new CustomEvent('tasksUpdated'))
        toast.success('Task updated')
      } else {
        toast.success('Message sent')
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to send message'
      setError(errorMessage)
      toast.error(errorMessage)
      throw err
    } finally {
      setIsLoading(false)
    }
  }

  const handleQuickAction = (action: string) => {
    if (action === 'create') {
      handleSendMessage('I want to create a new task')
    } else if (action === 'show') {
      router.push('/dashboard/tasks')
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-120px)]">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center px-4">
            {/* Prompt */}
            <h2 className="text-3xl md:text-4xl font-bold text-neutral dark:text-cream mb-3">
              How can I help you today?
            </h2>
            <p className="text-neutral/60 dark:text-cream/60 mb-12 max-w-md">
              I can help you manage tasks, set reminders, and organize your day efficiently
            </p>

            {/* Quick Action Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 mb-8">
              <button
                onClick={() => handleQuickAction('create')}
                className="flex items-center gap-3 px-6 py-4 bg-primary text-cream rounded-xl font-medium hover:scale-105 hover:shadow-xl transition-all duration-300 focus:outline-none focus:ring-4 focus:ring-primary/50"
              >
                <Plus className="w-5 h-5" />
                Create a task
              </button>
              <button
                onClick={() => handleQuickAction('show')}
                className="flex items-center gap-3 px-6 py-4 bg-primary text-cream rounded-xl font-medium hover:scale-105 hover:shadow-xl transition-all duration-300 focus:outline-none focus:ring-4 focus:ring-primary/50"
              >
                <List className="w-5 h-5" />
                Show my tasks
              </button>
            </div>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto py-6 px-4">
            {messages.map((message) => (
              <ChatMessage key={message.id} message={message} />
            ))}
            {isLoading && (
              <div className="flex gap-3 justify-start mb-4">
                <div className="flex-shrink-0 w-10 h-10 rounded-full bg-primary flex items-center justify-center">
                  <div className="w-2 h-2 bg-cream rounded-full animate-bounce" />
                </div>
                <div className="bg-cream/10 dark:bg-cream/5 text-neutral dark:text-cream rounded-2xl px-5 py-3 max-w-[80%]">
                  <p className="text-sm">Thinking...</p>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 dark:bg-red-900/20 border-t border-red-200 dark:border-red-800 px-6 py-3">
          <p className="text-red-800 dark:text-red-400 text-sm">{error}</p>
        </div>
      )}

      {/* Input Area */}
      <div className="border-t border-neutral/10 dark:border-cream/10">
        <ChatInput onSend={handleSendMessage} disabled={isLoading} />
      </div>
    </div>
  )
}
