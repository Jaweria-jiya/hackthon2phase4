import { apiClient } from '@/lib/api-client'
import type { ChatRequest, ChatResponse, Conversation } from '@/types/chat'

/**
 * Chat API client for AI conversations
 */

export async function sendChatMessage(
  userId: string,
  request: ChatRequest
): Promise<ChatResponse> {
  console.log('[CHAT API] Sending message:', {
    userId,
    message: request.message,
    conversationId: request.conversation_id,
    url: `/api/${userId}/chat`
  })

  const response = await apiClient(`/api/${userId}/chat`, {
    method: 'POST',
    body: JSON.stringify(request),
  })

  console.log('[CHAT API] Response status:', response.status)

  if (!response.ok) {
    const error = await response.json()
    console.error('[CHAT API] Error response:', error)
    throw new Error(error.detail || 'Failed to send message')
  }

  const data = await response.json()
  console.log('[CHAT API] Success response:', data)
  return data
}

export async function getConversations(userId: string): Promise<Conversation[]> {
  const response = await apiClient(`/api/${userId}/conversations`)

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to fetch conversations')
  }

  return response.json()
}

export async function getConversation(
  userId: string,
  conversationId: string
): Promise<Conversation> {
  const response = await apiClient(`/api/${userId}/conversations/${conversationId}`)

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to fetch conversation')
  }

  return response.json()
}

export async function deleteConversation(
  userId: string,
  conversationId: string
): Promise<void> {
  const response = await apiClient(`/api/${userId}/conversations/${conversationId}`, {
    method: 'DELETE',
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to delete conversation')
  }
}

