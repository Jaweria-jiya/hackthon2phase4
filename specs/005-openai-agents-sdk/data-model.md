# Data Model - OpenAI Agents SDK Integration

**Feature**: 005-openai-agents-sdk
**Date**: 2026-02-06
**Status**: Planning Phase

---

## Overview

The Agent Reasoning Layer **reuses the existing database schema** from SPEC 2 (Stateless Chat API) without modifications. All agent state, including confirmation tracking and conversation context, is stored in the existing `conversations` and `messages` tables.

---

## Entity Relationship Diagram

```
users (Phase II)
  ↓ (1:N)
conversations (SPEC 2)
  ↓ (1:N)
messages (SPEC 2)
  ↓ (references)
tasks (Phase II)
```

---

## Entity: Conversation (Existing - No Changes)

**Source**: `backend/app/models/conversation.py` (SPEC 2)

**Description**: Represents a chat conversation between user and AI agent. Stores conversation metadata and system prompt configuration.

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Auto-generated | Unique conversation identifier |
| `user_id` | UUID | Foreign Key (users.id), Required, Indexed | Owner of the conversation |
| `title` | VARCHAR(500) | Optional | Conversation title (auto-generated or user-provided) |
| `system_prompt` | TEXT | Optional | Custom system prompt for this conversation |
| `model` | VARCHAR(100) | Required, Default: "gpt-4-turbo-preview" | OpenAI model used for this conversation |
| `total_tokens` | INTEGER | Required, Default: 0 | Cumulative token usage across all messages |
| `created_at` | TIMESTAMP | Required, Auto-generated | Creation timestamp |
| `updated_at` | TIMESTAMP | Required, Auto-updated | Last modification timestamp |

### Relationships

- **User**: Many-to-One relationship with `users` table
  - Foreign key: `user_id` → `users.id`
  - Cascade: DELETE (when user deleted, conversations deleted)

- **Messages**: One-to-Many relationship with `messages` table
  - One conversation has many messages
  - Messages ordered by `sequence` and `created_at`

### Indexes

1. **Primary Index**: `id` (UUID)
2. **User Index**: `user_id` (for filtering by user)
3. **Composite Index**: `(user_id, updated_at)` (for recent conversations)

### Agent-Specific Usage

**System Prompt Storage**:
- Agent's system prompt stored in `system_prompt` field
- If NULL, default system prompt from `prompts/system_prompt.txt` is used
- Allows per-conversation customization (future enhancement)

**Model Selection**:
- Agent can use different models per conversation
- Default: `gpt-4-turbo-preview` for best reasoning
- Can downgrade to `gpt-3.5-turbo` for cost optimization

---

## Entity: Message (Existing - Extended Usage)

**Source**: `backend/app/models/message.py` (SPEC 2)

**Description**: Represents a single message in a conversation. Stores user messages, assistant responses, and tool execution details.

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Auto-generated | Unique message identifier |
| `conversation_id` | UUID | Foreign Key (conversations.id), Required, Indexed | Parent conversation |
| `role` | ENUM | Required, Values: 'user', 'assistant', 'system', 'tool' | Message sender role |
| `content` | TEXT | Required | Message text content |
| `tool_calls` | JSONB | Optional | Tool invocations requested by assistant |
| `tool_results` | JSONB | Optional | Results from tool executions |
| `token_count` | INTEGER | Required, Default: 0 | Token count for this message |
| `sequence` | INTEGER | Required, Auto-increment | Message order in conversation |
| `finish_reason` | VARCHAR(50) | Optional | OpenAI finish reason (stop, tool_calls, length) |
| `created_at` | TIMESTAMP | Required, Auto-generated | Creation timestamp |

### Relationships

- **Conversation**: Many-to-One relationship with `conversations` table
  - Foreign key: `conversation_id` → `conversations.id`
  - Cascade: DELETE (when conversation deleted, messages deleted)

### Indexes

1. **Primary Index**: `id` (UUID)
2. **Conversation Index**: `conversation_id` (for loading conversation history)
3. **Composite Index**: `(conversation_id, sequence)` (for ordered retrieval)
4. **JSONB Index**: `tool_calls` (GIN index for confirmation queries)

### Agent-Specific Usage

#### Role Values

**'user'**: User's natural language input
```json
{
  "role": "user",
  "content": "Add a task to buy groceries tomorrow"
}
```

**'assistant'**: Agent's response (with or without tool calls)
```json
{
  "role": "assistant",
  "content": "I'll create that task for you.",
  "tool_calls": [
    {
      "id": "call_abc123",
      "type": "function",
      "function": {
        "name": "create_task",
        "arguments": "{\"title\":\"buy groceries\",\"scheduled_date\":\"2026-02-07\"}"
      }
    }
  ]
}
```

**'tool'**: Tool execution result
```json
{
  "role": "tool",
  "tool_call_id": "call_abc123",
  "content": "{\"success\":true,\"task\":{\"id\":\"...\",\"title\":\"buy groceries\"}}"
}
```

#### Confirmation State Tracking

**Pending Confirmation** (stored in `tool_calls` field):
```json
{
  "pending_confirmation": true,
  "action": "delete_task",
  "tool_call": {
    "id": "call_xyz789",
    "type": "function",
    "function": {
      "name": "delete_task",
      "arguments": "{\"task_id\":\"550e8400-e29b-41d4-a716-446655440000\"}"
    }
  },
  "expires_at": "2026-02-06T12:35:00Z"
}
```

**Confirmation Resolution**:
- User responds "yes" → Execute tool, clear pending state
- User responds "no" → Clear pending state, confirm cancellation
- Timeout (5 minutes) → Clear pending state, inform user

---

## Entity: Task (Existing - No Changes)

**Source**: `backend/app/models/task.py` (Phase II)

**Description**: Represents a user's task. Manipulated by agent through MCP tools.

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Auto-generated | Unique task identifier |
| `user_id` | UUID | Foreign Key (users.id), Required, Indexed | Owner of the task |
| `title` | VARCHAR(500) | Required, 1-500 chars | Task title/name |
| `description` | TEXT | Optional | Detailed task description |
| `scheduled_date` | DATE | Optional | When task is scheduled |
| `completed` | BOOLEAN | Required, Default: false | Completion status |
| `created_at` | TIMESTAMP | Required, Auto-generated | Creation timestamp |
| `updated_at` | TIMESTAMP | Required, Auto-updated | Last modification timestamp |

### Agent Interaction

**Agent NEVER accesses tasks table directly**. All task operations go through MCP tools:
- `create_task` → INSERT into tasks
- `list_tasks` → SELECT from tasks WHERE user_id = ?
- `update_task` → UPDATE tasks WHERE id = ? AND user_id = ?
- `delete_task` → DELETE from tasks WHERE id = ? AND user_id = ?
- `complete_task` → UPDATE tasks SET completed = NOT completed WHERE id = ? AND user_id = ?

---

## Data Flow Patterns

### Pattern 1: Simple Message Exchange (No Tools)

```
1. User sends message
   ↓
2. Save user message to messages table
   ↓
3. Load conversation context (last 50 messages)
   ↓
4. Call OpenAI API
   ↓
5. Save assistant response to messages table
   ↓
6. Return response to user
```

**Database Operations**:
- INSERT into messages (user message)
- SELECT from messages WHERE conversation_id = ? ORDER BY sequence DESC LIMIT 50
- INSERT into messages (assistant message)
- UPDATE conversations SET total_tokens = total_tokens + ?

### Pattern 2: Tool Execution (No Confirmation)

```
1. User: "Show me my tasks"
   ↓
2. Save user message
   ↓
3. Load context + call OpenAI
   ↓
4. OpenAI returns tool_calls: [list_tasks]
   ↓
5. Execute list_tasks tool
   ↓
6. Save tool result to messages
   ↓
7. Call OpenAI again with tool result
   ↓
8. Save assistant response
   ↓
9. Return response to user
```

**Database Operations**:
- INSERT into messages (user message)
- SELECT from messages (context)
- SELECT from tasks WHERE user_id = ? (tool execution)
- INSERT into messages (tool result)
- INSERT into messages (assistant response)
- UPDATE conversations (token count)

### Pattern 3: Confirmation Flow (Destructive Operation)

```
1. User: "Delete all my tasks"
   ↓
2. Save user message
   ↓
3. Load context + call OpenAI
   ↓
4. Agent recognizes destructive operation
   ↓
5. Save assistant message with pending_confirmation in tool_calls
   ↓
6. Agent: "Are you sure? This cannot be undone."
   ↓
7. User: "Yes"
   ↓
8. Load last message, check for pending_confirmation
   ↓
9. Execute pending tool call
   ↓
10. Clear pending state, save result
   ↓
11. Agent: "I've deleted all your tasks."
```

**Database Operations**:
- INSERT into messages (user message)
- SELECT from messages (context)
- INSERT into messages (assistant with pending_confirmation)
- SELECT from messages WHERE conversation_id = ? ORDER BY sequence DESC LIMIT 1 (check pending)
- DELETE from tasks WHERE user_id = ? (tool execution)
- UPDATE messages SET tool_calls = NULL WHERE id = ? (clear pending)
- INSERT into messages (confirmation result)

---

## Query Patterns

### Load Conversation Context

```sql
SELECT id, role, content, tool_calls, tool_results, sequence, created_at
FROM messages
WHERE conversation_id = $1
ORDER BY sequence DESC
LIMIT 50;
```

**Performance**: Uses `(conversation_id, sequence)` composite index, <50ms

### Check for Pending Confirmation

```sql
SELECT id, tool_calls
FROM messages
WHERE conversation_id = $1
  AND role = 'assistant'
  AND tool_calls IS NOT NULL
  AND tool_calls @> '{"pending_confirmation": true}'
ORDER BY sequence DESC
LIMIT 1;
```

**Performance**: Uses JSONB GIN index on `tool_calls`, <100ms

### List User Conversations

```sql
SELECT id, title, model, total_tokens, updated_at
FROM conversations
WHERE user_id = $1
ORDER BY updated_at DESC
LIMIT 20;
```

**Performance**: Uses `(user_id, updated_at)` composite index, <50ms

---

## State Transitions

### Conversation Lifecycle

```
[Created] → active
    ↓
[Messages Added] → active
    ↓
[User Inactive] → dormant (no new messages for 24 hours)
    ↓
[User Returns] → active
    ↓
[User Deletes] → deleted (soft delete, archived)
```

### Message Lifecycle

```
[User Input] → role='user', saved immediately
    ↓
[AI Processing] → (no database state)
    ↓
[Tool Call Needed] → role='assistant', tool_calls populated
    ↓
[Tool Execution] → role='tool', tool_results populated
    ↓
[Final Response] → role='assistant', content populated
```

### Confirmation State Machine

```
[No Pending] → normal operation
    ↓
[Destructive Operation Detected] → pending_confirmation=true
    ↓
[User Confirms] → execute tool, clear pending
    ↓
[No Pending] → normal operation

OR

[Pending] → timeout after 5 minutes → clear pending, inform user
```

---

## Data Validation

### Message Validation

1. **Content Length**:
   - User messages: 1-10,000 characters
   - Assistant messages: No limit (generated by AI)
   - Tool results: No limit (JSON data)

2. **Role Validation**:
   - Must be one of: 'user', 'assistant', 'system', 'tool'
   - 'tool' messages must have `tool_call_id`
   - 'assistant' messages with tool_calls must have valid JSON

3. **Sequence Validation**:
   - Auto-incremented per conversation
   - No gaps allowed
   - Enforced at application level

### Conversation Validation

1. **User Isolation**:
   - All queries filtered by `user_id`
   - No cross-user access possible
   - Enforced at ORM level

2. **Model Validation**:
   - Must be valid OpenAI model name
   - Validated against allowed list in config

---

## Performance Considerations

### Token Usage Tracking

**Per Message**:
- Counted using tiktoken before saving
- Stored in `token_count` field
- Aggregated in `conversations.total_tokens`

**Per Conversation**:
- Updated after each message exchange
- Used for cost tracking and analytics
- Indexed for reporting queries

### Context Window Management

**Strategy**: Load last 50 messages, truncate if exceeds model limit
- GPT-4-turbo: 128K tokens (rarely hit with 50 messages)
- GPT-3.5-turbo: 16K tokens (may need truncation)

**Truncation Logic** (in `ai_service.py`):
1. Always keep system prompt
2. Always keep most recent user message
3. Remove oldest messages until within limit

### Database Performance

**Expected Query Times**:
- Load conversation context: <50ms (indexed)
- Check pending confirmation: <100ms (JSONB index)
- Save message: <50ms (single INSERT)
- Update token count: <30ms (single UPDATE)

**Optimization**:
- Connection pooling (already configured)
- Prepared statements (SQLModel default)
- Composite indexes on hot paths

---

## Data Security

### User Isolation

**Enforcement Levels**:
1. **Application Level**: All queries include `WHERE user_id = ?`
2. **ORM Level**: SQLModel relationships enforce foreign keys
3. **Database Level**: Foreign key constraints prevent orphans

**No Cross-User Access**:
- Conversations filtered by user_id
- Messages filtered by conversation_id (which is user-owned)
- Tasks filtered by user_id (in MCP tools)

### Sensitive Data

**What's Stored**:
- User messages (may contain personal information)
- Task details (user's todo items)
- Tool execution results (task data)

**What's NOT Stored**:
- User passwords (hashed in users table)
- JWT tokens (stateless, not persisted)
- OpenAI API keys (environment variables only)

### Data Retention

**Current Policy**: Indefinite retention
**Future Considerations**:
- Soft delete conversations after 90 days of inactivity
- Archive old messages to cold storage
- GDPR compliance: user data export and deletion

---

## Migration Strategy

### No Database Changes Required ✅

The existing schema from SPEC 2 fully supports the Agent Reasoning Layer:
- ✅ Conversations table exists
- ✅ Messages table exists with JSONB fields
- ✅ Indexes are sufficient
- ✅ Foreign keys enforce relationships

### Optional Enhancements (Future)

1. **Add JSONB Index on tool_calls** (if not exists):
```sql
CREATE INDEX idx_messages_tool_calls ON messages USING GIN (tool_calls);
```

2. **Add Composite Index for Recent Conversations** (if not exists):
```sql
CREATE INDEX idx_conversations_user_updated ON conversations (user_id, updated_at DESC);
```

3. **Add Partial Index for Pending Confirmations**:
```sql
CREATE INDEX idx_messages_pending_confirmations
ON messages (conversation_id, sequence DESC)
WHERE tool_calls @> '{"pending_confirmation": true}';
```

---

## Summary

The Agent Reasoning Layer leverages the existing database schema from SPEC 2 without modifications. Key design decisions:

1. **No New Tables**: All agent state stored in existing `conversations` and `messages` tables
2. **JSONB for Flexibility**: `tool_calls` field stores confirmation state and tool invocations
3. **Stateless Architecture**: All context reconstructed from database on each request
4. **User Isolation**: Enforced at multiple levels (application, ORM, database)
5. **Performance**: Indexed queries ensure <100ms response times
6. **Security**: No sensitive data exposure, proper foreign key constraints

**Status**: ✅ Data model documented, no schema changes required
