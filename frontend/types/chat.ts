// Chat API types
export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  sequence: number
  token_count: number
  created_at: string
}

export interface ChatRequest {
  message: string
  conversation_id?: string
}

export interface ChatResponse {
  conversation_id: string
  user_message: ChatMessage
  assistant_message: ChatMessage
  tokens_used: number
}

export interface Conversation {
  id: string
  user_id: string
  title: string | null
  system_prompt: string | null
  model: string
  total_tokens: number
  created_at: string
  updated_at: string
}
