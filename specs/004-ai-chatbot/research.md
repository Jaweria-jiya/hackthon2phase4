# Research: AI-Native Todo Chatbot

**Feature**: 004-ai-chatbot
**Date**: 2026-02-05
**Status**: Complete

## Overview

This document captures research findings and architectural decisions for integrating a natural language chat interface into the existing Phase II Todo application.

## Research Areas

### 1. ChatKit Integration with Next.js App Router

**Question**: How to integrate OpenAI ChatKit UI in Next.js 16+ App Router?

**Findings**:
- ChatKit is a React component library requiring client-side interactivity
- Next.js App Router defaults to Server Components
- Need explicit `"use client"` directive for ChatKit wrapper

**Decision**:
- Create `ChatWindow.tsx` as Client Component with `"use client"` directive
- Wrap ChatKit components and manage local state (message input, optimistic updates)
- Parent `ChatPage.tsx` remains Server Component for initial data fetching

**Rationale**: Minimizes client-side JavaScript while maintaining interactivity where needed. Follows Next.js best practices for Server/Client Component boundaries.

---

### 2. JWT Extraction and Injection

**Question**: How to extract JWT from Better Auth and attach to chat API requests?

**Findings**:
- Better Auth stores session in httpOnly cookies
- Better Auth provides `auth()` helper for server-side session access
- Client-side needs session token for API calls

**Decision**:
- Create `chat-api-client.ts` that uses Better Auth's `useSession()` hook
- Extract JWT from session object
- Attach as `Authorization: Bearer <token>` header
- Centralize all chat API calls through this client

**Rationale**: Single point of JWT management, consistent with Phase II pattern, reduces duplication and potential security issues.

**Implementation Pattern**:
```typescript
// lib/chat-api-client.ts
import { useSession } from '@/lib/auth'

export async function sendChatMessage(userId: string, message: string, conversationId?: string) {
  const session = useSession()
  const token = session?.token

  const response = await fetch(`${API_URL}/api/${userId}/chat`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ message, conversation_id: conversationId })
  })

  return response.json()
}
```

---

### 3. Conversation ID Persistence

**Question**: Where to store conversation_id for resuming conversations?

**Options Evaluated**:
1. **URL Parameter**: `/chat?conversation_id=abc-123`
   - Pros: Shareable, browser back/forward support, survives refresh
   - Cons: Visible in URL, requires URL parsing

2. **localStorage**: `localStorage.setItem('current_conversation', 'abc-123')`
   - Pros: Persists across sessions, simple API
   - Cons: Not shareable, no browser history support

3. **Session Storage**: `sessionStorage.setItem('conversation_id', 'abc-123')`
   - Pros: Cleared on tab close, simple API
   - Cons: Lost on tab close, not shareable

**Decision**: URL parameter as primary, localStorage as fallback

**Rationale**:
- URL parameters enable shareable conversation links
- Browser back/forward navigation works naturally
- localStorage fallback for new conversations (before first message)
- Aligns with modern chat UX (Slack, Discord use URL-based conversation IDs)

**Implementation**:
```typescript
// On page load
const searchParams = useSearchParams()
const conversationId = searchParams.get('conversation_id') || localStorage.getItem('last_conversation')

// On new message
if (response.conversation_id) {
  router.push(`/chat?conversation_id=${response.conversation_id}`)
  localStorage.setItem('last_conversation', response.conversation_id)
}
```

---

### 4. MCP Tool Implementation Architecture

**Question**: How to integrate MCP SDK with FastAPI and ensure tools call Phase II endpoints?

**Findings**:
- MCP SDK provides tool registration and execution framework
- OpenAI Agents SDK can consume MCP tools
- Tools need access to user context (user_id, JWT) for authorization

**Decision**: MCP tools as thin wrappers around Phase II REST endpoints

**Architecture**:
```
User Message → AI Agent → MCP Tool → Phase II Endpoint → Database
                  ↓
            Tool Result → AI Response → User
```

**Rationale**:
- Reuses existing Phase II validation, authorization, business logic
- Maintains AI-Data Separation (Principle XVI)
- No duplicate code or logic
- Consistent security model

**Implementation Pattern**:
```python
# services/mcp_tools.py
from mcp import Tool
import httpx

class CreateTaskTool(Tool):
    name = "create_task"
    description = "Create a new todo task"

    async def execute(self, title: str, description: str = None):
        # Call Phase II endpoint with user's JWT
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{API_BASE}/api/{self.user_id}/tasks",
                headers={"Authorization": f"Bearer {self.user_jwt}"},
                json={"title": title, "description": description}
            )
            return response.json()
```

---

### 5. Stateless Server Architecture

**Question**: How to maintain conversation context without in-memory state?

**Findings**:
- OpenAI Agents SDK requires conversation history for context
- Storing in memory violates Principle XIV (Stateless Architecture)
- Database queries must be optimized for frequent context loading

**Decision**: Database-backed conversation context with optimized queries

**Schema Design**:
- `conversations` table: Metadata (user_id, title, timestamps)
- `messages` table: Full message history with tool calls/results
- Composite indexes for fast retrieval: `(conversation_id, created_at ASC)`

**Context Loading Strategy**:
- Load last 20 messages on each request (configurable via env var)
- Use database query with `LIMIT 20 ORDER BY created_at DESC`
- Reverse order in application code for chronological context
- Pagination support for loading older messages (UI feature)

**Performance Optimization**:
- Index on `(conversation_id, created_at)` for fast message retrieval
- JSONB columns for tool_calls/tool_results (efficient storage, queryable)
- Connection pooling for database (existing in Phase II)

**Rationale**:
- Enables horizontal scaling (any server can handle any request)
- Survives server restarts (Principle XIV requirement)
- Audit trail for debugging and compliance
- Configurable context window balances quality vs performance

---

## Technology Stack Decisions

### Frontend

**Chosen Technologies**:
- Next.js 16+ App Router (existing)
- React 18+ (existing)
- OpenAI ChatKit UI (new)
- Better Auth (existing)
- Tailwind CSS (existing)

**Rationale**: Leverages existing Phase II stack, adds only ChatKit for chat UI.

### Backend

**Chosen Technologies**:
- FastAPI (existing)
- OpenAI Agents SDK (new)
- MCP SDK - @modelcontextprotocol/sdk (new)
- SQLModel (existing)
- Neon PostgreSQL (existing)

**Rationale**: Minimal new dependencies, reuses Phase II infrastructure.

---

## Security Considerations

### JWT Validation
- All chat endpoints require JWT (existing middleware)
- User_id in URL must match token `sub` claim
- Conversations filtered by authenticated user_id

### Data Isolation
- Database queries include `WHERE user_id = <authenticated_user>`
- MCP tools inherit user context from chat endpoint
- No cross-user conversation access

### Error Handling
- Tool execution errors returned to AI (not exposed to user directly)
- AI generates user-friendly error messages
- Sensitive information (stack traces, DB errors) logged server-side only

---

## Performance Targets

| Metric | Target | Rationale |
|--------|--------|-----------|
| Chat response time | <2s (p95) | User expectation for conversational UI |
| Context load time | <500ms | Frequent operation, must be fast |
| Concurrent users | 1000 | Phase II target, chat should match |
| Tool execution | <1s | Most tools are simple CRUD operations |
| Database queries | <100ms | Indexed queries, connection pooling |

---

## Risks and Mitigations

### Risk 1: ChatKit Compatibility
- **Risk**: ChatKit may have breaking changes or compatibility issues
- **Mitigation**: Wrapper component isolates ChatKit, can swap if needed

### Risk 2: AI Hallucinations
- **Risk**: AI might claim to perform actions without calling tools
- **Mitigation**: Principle XVI enforcement, all mutations via MCP tools only

### Risk 3: Context Window Limitations
- **Risk**: 20 messages may be insufficient for complex conversations
- **Mitigation**: Configurable limit, pagination for older messages

### Risk 4: Performance Degradation
- **Risk**: Database queries for context loading may slow down
- **Mitigation**: Composite indexes, connection pooling, monitoring

---

## Open Questions (Resolved)

All research questions have been resolved. No blocking issues identified.

---

## References

- Next.js App Router Documentation: https://nextjs.org/docs/app
- OpenAI ChatKit: https://github.com/openai/chatkit
- MCP Protocol Specification: https://modelcontextprotocol.io/
- Better Auth Documentation: https://better-auth.com/
- Constitution v1.2.0: `.specify/memory/constitution.md`
