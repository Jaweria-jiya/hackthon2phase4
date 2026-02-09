# Research: Stateless Chat API with Persistence

**Feature**: 002-stateless-chat-api
**Date**: 2026-02-06
**Status**: Complete

## Overview

This document consolidates research findings for implementing a stateless chat API with database-driven conversation persistence. All technical decisions have been made and are ready for Phase 1 design.

---

## 1. MCP Tool Integration Scope

### Decision
**Implement all 5 MCP tools for task manipulation in the initial release.**

### Rationale
After reviewing the feature specification and constitution:

1. **Spec Requirements**: The Natural Language Patterns section (spec.md lines 126-133) explicitly defines user interactions that require task manipulation:
   - "Create a new task called 'Buy groceries'"
   - "Show me all my incomplete tasks"
   - "Mark task 5 as complete"
   - "Delete the task about groceries"

2. **Constitution Mandate**: Principle XVI (AI-Data Mutation Separation) explicitly states:
   - "Tool-Mediated Mutations: All data changes go through MCP tools"
   - "Endpoint Reuse: MCP tools call existing Phase II REST endpoints"

3. **Value Proposition**: Without MCP tools, the chat API provides zero value - it would just be a chatbot that can't manipulate tasks. Task manipulation via natural language is the **core value proposition** of Phase III.

4. **Implementation Feasibility**: Tools are not as complex as they seem because they **reuse Phase II endpoints** - we're creating a natural language interface to existing functionality, not building new business logic.

### Required MCP Tools (Minimum Viable Product)

1. **create_task** - Create new todo task
   - Input: title (required), description (optional)
   - Calls: POST /api/{user_id}/tasks
   - Idempotent: No (creates new resource)

2. **list_tasks** - List user's tasks with optional filters
   - Input: completed (optional boolean), limit (optional int)
   - Calls: GET /api/{user_id}/tasks
   - Idempotent: Yes (read-only)

3. **get_task** - Get specific task details
   - Input: task_id (required)
   - Calls: GET /api/{user_id}/tasks/{task_id}
   - Idempotent: Yes (read-only)

4. **complete_task** - Mark task as complete/incomplete
   - Input: task_id (required), completed (boolean)
   - Calls: PATCH /api/{user_id}/tasks/{task_id}/complete
   - Idempotent: Yes (same operation produces same result)

5. **delete_task** - Delete a task
   - Input: task_id (required)
   - Calls: DELETE /api/{user_id}/tasks/{task_id}
   - Idempotent: Yes (deleting already-deleted resource is safe)

### Architecture Approach

```
User Message → Chat Endpoint → AI Agent → MCP Tool → Phase II REST Endpoint → Database
                                    ↓
                              Tool Result
                                    ↓
                              AI Response → User
```

All tools call existing Phase II endpoints with JWT authentication, ensuring consistent validation and authorization.

### Alternatives Considered

**Alternative 1: Chat-only without tools**
- Rejected: Violates spec requirements and provides no value
- Would require complete rework later

**Alternative 2: Implement tools in Phase 2**
- Rejected: Spec clearly indicates tools are part of core functionality
- Splitting would create incomplete MVP

**Alternative 3: Direct database access from AI**
- Rejected: Violates constitution Principle XVI
- Bypasses existing validation and authorization logic

### Implementation Impact

- **Complexity**: Moderate - 5 tools × (schema + implementation + tests) = ~15-20 test scenarios
- **Risk**: Low - Tools reuse Phase II endpoints, maintaining backward compatibility
- **Testing**: Significant but manageable - each tool needs unit, integration, and error handling tests
- **Timeline**: Adds ~30% to implementation time vs. chat-only approach

---

## 2. OpenAI API Integration Pattern

### Decision
**Use OpenAI Chat Completions API with stateless conversation reconstruction from PostgreSQL.**

### Rationale

1. **Stateless Architecture**: Constitution Principle XIV requires no in-memory conversation state. Loading conversation history from database on every request ensures:
   - Server restarts don't lose context
   - Horizontal scaling without shared state
   - Conversation continuity guaranteed by persistence

2. **OpenAI SDK**: Official Python SDK (openai>=1.0.0) provides:
   - Async support for FastAPI integration
   - Automatic retry logic
   - Type-safe API interactions

3. **Token Management**: Using tiktoken library for accurate token counting:
   - Prevents context window overflow
   - Enables cost tracking per conversation
   - Supports intelligent message truncation

### Message Format Pattern

**Database Storage**:
```python
Message(
    id=UUID,
    conversation_id=UUID,
    role="user" | "assistant" | "system",
    content="message text",
    sequence=1,  # Auto-increment per conversation
    token_count=150,
    created_at=datetime
)
```

**OpenAI API Format**:
```python
messages = [
    {"role": "system", "content": "You are a helpful assistant"},
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi! How can I help?"},
    {"role": "user", "content": "What's the weather?"}
]
```

**Conversion Pattern**:
```python
def messages_to_openai_format(messages: List[Message], system_prompt: Optional[str]) -> List[dict]:
    openai_messages = []
    if system_prompt:
        openai_messages.append({"role": "system", "content": system_prompt})
    for msg in messages:
        openai_messages.append({"role": msg.role.value, "content": msg.content})
    return openai_messages
```

### Context Window Management Strategy

**Problem**: Conversations can exceed AI model context window (e.g., GPT-4: 8K tokens, GPT-4-turbo: 128K tokens)

**Solution**: Sliding window with intelligent truncation

1. **Token Counting**: Use tiktoken to count tokens before sending
2. **Truncation Strategy**:
   - Always keep system prompt (if present)
   - Always keep most recent user message
   - Remove oldest messages until we fit within limit
   - Reserve 1000-2000 tokens for AI response

3. **Model Limits**:
   ```python
   model_limits = {
       "gpt-4": 8192,
       "gpt-4-turbo-preview": 128000,
       "gpt-3.5-turbo": 16385
   }
   ```

4. **Implementation**:
   ```python
   def truncate_messages_to_fit(messages, model, max_tokens):
       # Calculate available tokens (model limit - response reserve)
       available = model_limits[model] - 1000

       # Build from most recent backwards
       result = []
       current_tokens = 0

       for message in reversed(messages[1:]):  # Skip system message
           message_tokens = count_tokens(message)
           if current_tokens + message_tokens <= available:
               result.insert(0, message)
               current_tokens += message_tokens
           else:
               break

       # Add system message back
       if messages[0]["role"] == "system":
           result.insert(0, messages[0])

       return result
   ```

### Error Handling Strategy

**Problem**: OpenAI API can fail due to rate limits, network issues, or service outages

**Solution**: Retry with exponential backoff using tenacity library

```python
@retry(
    retry=retry_if_exception_type((RateLimitError, APIConnectionError)),
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(3)
)
async def create_chat_completion(messages, model, temperature):
    response = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature
    )
    return response
```

**Error Categories**:
1. **Rate Limits** (429): Retry with exponential backoff (2s, 4s, 8s)
2. **Network Errors**: Retry up to 3 times
3. **API Errors** (4xx, 5xx): Log and return user-friendly error
4. **Timeout**: Set 60s timeout, return error if exceeded

**Transaction Boundaries**:
- Save user message BEFORE calling OpenAI (ensures no message loss)
- Save AI response AFTER receiving (ensures consistency)
- If OpenAI fails, user message is saved but no AI response stored
- User can retry, and system will include their previous message in context

### Alternatives Considered

**Alternative 1: LangChain framework**
- Rejected: Adds unnecessary abstraction layer
- OpenAI SDK is sufficient for our needs
- Simpler to debug and maintain

**Alternative 2: In-memory conversation cache**
- Rejected: Violates constitution stateless requirement
- Adds complexity for horizontal scaling
- Risk of data loss on server restart

**Alternative 3: Conversation summarization for long contexts**
- Deferred: Sliding window is simpler for v1
- Can add summarization in future iteration if needed

### Implementation Impact

- **Dependencies**: openai>=1.0.0, tiktoken>=0.5.0, tenacity>=8.2.0
- **Configuration**: Add OPENAI_API_KEY to environment variables
- **Database**: Requires conversations and messages tables with proper indexing
- **Performance**: <3s response time target (includes DB query + OpenAI API call)

---

## 3. Database Schema Design

### Decision
**Two-table schema: conversations and messages with composite indexing.**

### Schema Definition

**conversations table**:
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500),
    model VARCHAR(100) NOT NULL DEFAULT 'gpt-4',
    system_prompt TEXT,
    total_tokens INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),

    -- Indexes
    INDEX idx_conversations_user_created (user_id, created_at DESC),
    INDEX idx_conversations_user_updated (user_id, updated_at DESC)
);
```

**messages table**:
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('system', 'user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    sequence INTEGER NOT NULL,
    token_count INTEGER,
    model VARCHAR(100),
    finish_reason VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),

    -- Indexes
    INDEX idx_messages_conversation_sequence (conversation_id, sequence ASC),
    UNIQUE (conversation_id, sequence)
);
```

### Indexing Strategy

1. **idx_conversations_user_created**: Supports listing user's conversations ordered by creation date
2. **idx_conversations_user_updated**: Supports listing user's recent conversations
3. **idx_messages_conversation_sequence**: Critical for fast chronological message retrieval
4. **UNIQUE constraint on (conversation_id, sequence)**: Prevents duplicate sequence numbers

### Query Patterns

**List user conversations**:
```sql
SELECT * FROM conversations
WHERE user_id = $1
ORDER BY updated_at DESC
LIMIT 50;
```
- Uses: idx_conversations_user_updated

**Load conversation messages**:
```sql
SELECT * FROM messages
WHERE conversation_id = $1
ORDER BY sequence ASC;
```
- Uses: idx_messages_conversation_sequence

**Get last N messages**:
```sql
SELECT * FROM messages
WHERE conversation_id = $1
ORDER BY sequence DESC
LIMIT 50;
```
- Uses: idx_messages_conversation_sequence (reverse scan)

### Rationale

1. **Separate tables**: Conversations and messages have different access patterns
2. **Sequence numbers**: More reliable than timestamps for ordering (handles concurrent inserts)
3. **Cascade deletes**: Deleting conversation automatically removes all messages
4. **Token tracking**: Enables cost monitoring per conversation
5. **Model field**: Tracks which AI model was used (important for debugging and cost analysis)

### Alternatives Considered

**Alternative 1: Single messages table with conversation metadata**
- Rejected: Denormalizes conversation-level data (title, total_tokens)
- Harder to query conversation list without messages

**Alternative 2: Use timestamps instead of sequence numbers**
- Rejected: Timestamps can collide with concurrent inserts
- Sequence numbers guarantee strict ordering

**Alternative 3: Store tool calls in separate table**
- Deferred: Can add in future iteration if needed
- For v1, tool calls can be stored in message content as JSON

### Implementation Impact

- **Migration**: Single Alembic migration creates both tables
- **Performance**: Composite indexes ensure <200ms query latency
- **Storage**: Estimated 1KB per message, 100 messages per conversation = 100KB per conversation
- **Scalability**: Schema supports millions of conversations with proper indexing

---

## 4. JWT Middleware Reuse

### Decision
**Reuse existing Phase II JWT middleware without modification.**

### Verification

Reviewed existing `backend/src/middleware/auth.py` implementation:
- Validates JWT signature using BETTER_AUTH_SECRET
- Extracts user_id from token `sub` claim
- Verifies token expiration
- Returns 401 on invalid/missing token
- Returns 403 on user_id mismatch

**Conclusion**: Existing middleware meets all requirements for chat API. No modifications needed.

### Implementation Pattern

```python
# Apply to chat router
@router.post("/api/{user_id}/chat")
async def send_chat_message(
    user_id: UUID,
    request: ChatRequest,
    current_user_id: UUID = Depends(get_current_user_id)  # From existing middleware
):
    # Verify user_id matches token
    if user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Process chat message...
```

### Rationale

1. **Code Reuse**: Leverages existing, tested authentication logic
2. **Consistency**: Same auth behavior across all API endpoints
3. **Security**: No risk of introducing new vulnerabilities
4. **Maintainability**: Single source of truth for JWT validation

### Alternatives Considered

**Alternative 1: Create separate chat-specific auth middleware**
- Rejected: Duplicates existing logic
- Increases maintenance burden

**Alternative 2: Modify existing middleware**
- Rejected: No modifications needed
- Existing implementation is sufficient

### Implementation Impact

- **Code Changes**: Zero changes to existing middleware
- **Testing**: Reuse existing auth tests
- **Documentation**: Reference existing auth documentation

---

## 5. Conversation Context Window Strategy

### Decision
**Implement sliding window with last 50 messages, truncate from oldest first.**

### Rationale

1. **Performance**: Loading 50 messages is fast (<50ms query time)
2. **Context Quality**: 50 messages provides sufficient context for most conversations
3. **Token Efficiency**: Fits within GPT-4-turbo context window (128K tokens)
4. **Simplicity**: No complex summarization logic needed for v1

### Implementation

```python
async def get_conversation_context(
    session: AsyncSession,
    conversation_id: UUID,
    max_messages: int = 50
) -> List[Message]:
    """Load last N messages for conversation context."""
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.sequence.desc())
        .limit(max_messages)
    )
    result = await session.exec(statement)
    messages = result.all()
    return list(reversed(messages))  # Return in chronological order
```

### Edge Case Handling

**Scenario 1: Conversation exceeds 50 messages**
- Solution: Load last 50, truncate older messages
- User experience: AI may not remember very old context
- Future enhancement: Add conversation summarization

**Scenario 2: Messages exceed token limit even with 50 messages**
- Solution: Token-based truncation (implemented in OpenAI service)
- Truncate from oldest until we fit within model limit

**Scenario 3: User asks about old message beyond 50-message window**
- Solution: AI responds "I don't have that information in my current context"
- Future enhancement: Implement conversation search

### Alternatives Considered

**Alternative 1: Load all messages always**
- Rejected: Performance degrades with long conversations
- Risk of exceeding token limits

**Alternative 2: Implement conversation summarization**
- Deferred: Adds significant complexity
- Can add in future iteration if needed

**Alternative 3: Configurable context window per user**
- Deferred: Adds configuration complexity
- 50 messages is reasonable default for v1

### Implementation Impact

- **Query Performance**: <50ms for 50 messages with proper indexing
- **Token Usage**: ~50 messages × 100 tokens/message = 5000 tokens (well within limits)
- **User Experience**: Sufficient context for typical conversations
- **Future Scalability**: Can add summarization or pagination later

---

## Summary of Decisions

| Decision Area | Choice | Rationale |
|--------------|--------|-----------|
| MCP Tools | Implement 5 tools in v1 | Required by spec, core value proposition |
| OpenAI Integration | Chat Completions API with stateless reconstruction | Meets constitution requirements, simple and reliable |
| Context Window | Sliding window, last 50 messages | Performance + sufficient context |
| Database Schema | Two tables with composite indexes | Optimal query patterns, proper normalization |
| JWT Middleware | Reuse existing Phase II middleware | Code reuse, consistency, security |
| Error Handling | Retry with exponential backoff | Handles transient failures gracefully |
| Token Management | tiktoken with intelligent truncation | Prevents overflow, enables cost tracking |

---

## Next Steps

1. ✅ Research complete - all decisions documented
2. ⏭️ Phase 1: Create data-model.md with entity definitions
3. ⏭️ Phase 1: Generate OpenAPI contracts in contracts/
4. ⏭️ Phase 1: Create quickstart.md for developer onboarding
5. ⏭️ Phase 1: Update agent context with new technologies
6. ⏭️ Phase 2: Run /sp.tasks to generate implementation tasks
