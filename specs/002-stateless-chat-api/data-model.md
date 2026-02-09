# Data Model: Stateless Chat API

**Feature**: 002-stateless-chat-api
**Date**: 2026-02-06
**Status**: Design Complete

## Overview

This document defines the data entities, relationships, validation rules, and state transitions for the stateless chat API feature. All entities are designed to support stateless conversation reconstruction from PostgreSQL.

---

## Entity Definitions

### 1. Conversation

**Purpose**: Represents a chat session between a user and the AI assistant.

**Attributes**:
- `id` (UUID, Primary Key): Unique conversation identifier
- `user_id` (UUID, Foreign Key → users.id): Owner of the conversation
- `title` (String, Optional, max 500 chars): Human-readable conversation title
- `model` (String, Required, max 100 chars): AI model used (e.g., "gpt-4-turbo-preview")
- `system_prompt` (Text, Optional): Custom system prompt for this conversation
- `total_tokens` (Integer, Default 0): Cumulative token usage for cost tracking
- `created_at` (Timestamp, Required): Conversation creation time
- `updated_at` (Timestamp, Required): Last message timestamp

**Relationships**:
- One-to-Many with Message (one conversation has many messages)
- Many-to-One with User (many conversations belong to one user)

**Validation Rules**:
- `user_id` MUST reference existing user in users table
- `title` MUST be ≤ 500 characters if provided
- `model` MUST be non-empty string
- `total_tokens` MUST be ≥ 0
- `created_at` and `updated_at` MUST be valid timestamps

**Indexes**:
- Primary: `id` (UUID primary key)
- Composite: `(user_id, created_at DESC)` - for listing user's conversations by creation date
- Composite: `(user_id, updated_at DESC)` - for listing user's recent conversations

**Constraints**:
- Foreign Key: `user_id` REFERENCES users(id) ON DELETE CASCADE
- Check: `total_tokens >= 0`
- Check: `LENGTH(title) <= 500`

**State Transitions**:
```
Created (no messages) → Active (has messages) → [Future: Archived]
```

**Business Rules**:
- Conversations are automatically created when user sends first message without conversation_id
- Conversations are isolated by user_id (enforced at query level)
- Deleting a conversation cascades to all its messages
- `updated_at` is automatically updated when new message is added

---

### 2. Message

**Purpose**: Represents a single message in a conversation (user or AI).

**Attributes**:
- `id` (UUID, Primary Key): Unique message identifier
- `conversation_id` (UUID, Foreign Key → conversations.id): Parent conversation
- `role` (Enum, Required): Message role - "system" | "user" | "assistant" | "tool"
- `content` (Text, Required): Message text content
- `sequence` (Integer, Required): Sequential order within conversation (1, 2, 3, ...)
- `token_count` (Integer, Optional): Number of tokens in this message
- `model` (String, Optional, max 100 chars): AI model that generated this message (for assistant messages)
- `finish_reason` (String, Optional, max 50 chars): OpenAI finish reason (e.g., "stop", "length")
- `created_at` (Timestamp, Required): Message creation time

**Relationships**:
- Many-to-One with Conversation (many messages belong to one conversation)

**Validation Rules**:
- `conversation_id` MUST reference existing conversation
- `role` MUST be one of: "system", "user", "assistant", "tool"
- `content` MUST be non-empty
- `content` MUST be ≤ 10,000 characters
- `sequence` MUST be > 0
- `sequence` MUST be unique within conversation
- `token_count` MUST be ≥ 0 if provided

**Indexes**:
- Primary: `id` (UUID primary key)
- Composite: `(conversation_id, sequence ASC)` - for chronological message retrieval
- Unique: `(conversation_id, sequence)` - prevents duplicate sequence numbers

**Constraints**:
- Foreign Key: `conversation_id` REFERENCES conversations(id) ON DELETE CASCADE
- Check: `role IN ('system', 'user', 'assistant', 'tool')`
- Check: `LENGTH(content) > 0 AND LENGTH(content) <= 10000`
- Check: `sequence > 0`
- Unique: `(conversation_id, sequence)`

**State Transitions**:
```
Created (immutable - no updates or deletes in v1)
```

**Business Rules**:
- Messages are immutable once created (no updates or deletes)
- Sequence numbers auto-increment per conversation (1, 2, 3, ...)
- User messages are saved BEFORE calling AI (ensures no message loss)
- AI messages are saved AFTER receiving response (ensures consistency)
- Messages are always retrieved in chronological order (sequence ASC)

---

### 3. User (Existing Entity - No Changes)

**Purpose**: Represents an authenticated user (from Phase II).

**Attributes**:
- `id` (UUID, Primary Key): Unique user identifier
- `email` (String, Unique): User email address
- `password_hash` (String): Hashed password
- `created_at` (Timestamp): Account creation time

**Relationships**:
- One-to-Many with Conversation (one user has many conversations)
- One-to-Many with Task (one user has many tasks - Phase II)

**Notes**:
- No schema changes required for chat feature
- Existing JWT authentication provides user_id for conversation isolation

---

### 4. Task (Existing Entity - No Changes)

**Purpose**: Represents a todo task (from Phase II).

**Attributes**:
- `id` (UUID, Primary Key): Unique task identifier
- `user_id` (UUID, Foreign Key): Task owner
- `title` (String): Task title
- `description` (Text, Optional): Task description
- `completed` (Boolean): Completion status
- `created_at` (Timestamp): Task creation time
- `updated_at` (Timestamp): Last update time

**Relationships**:
- Many-to-One with User (many tasks belong to one user)

**Notes**:
- MCP tools will interact with tasks via Phase II REST endpoints
- No direct database access from chat feature

---

## Entity Relationships Diagram

```
┌─────────────────┐
│     User        │
│  (Phase II)     │
│─────────────────│
│ id (PK)         │
│ email           │
│ password_hash   │
│ created_at      │
└────────┬────────┘
         │
         │ 1:N
         │
         ├──────────────────────────────┐
         │                              │
         ▼                              ▼
┌─────────────────┐            ┌─────────────────┐
│  Conversation   │            │      Task       │
│   (Phase III)   │            │   (Phase II)    │
│─────────────────│            │─────────────────│
│ id (PK)         │            │ id (PK)         │
│ user_id (FK)    │            │ user_id (FK)    │
│ title           │            │ title           │
│ model           │            │ description     │
│ system_prompt   │            │ completed       │
│ total_tokens    │            │ created_at      │
│ created_at      │            │ updated_at      │
│ updated_at      │            └─────────────────┘
└────────┬────────┘
         │
         │ 1:N
         │
         ▼
┌─────────────────┐
│    Message      │
│   (Phase III)   │
│─────────────────│
│ id (PK)         │
│ conversation_id │
│ role            │
│ content         │
│ sequence        │
│ token_count     │
│ model           │
│ finish_reason   │
│ created_at      │
└─────────────────┘
```

---

## Query Patterns

### Pattern 1: List User's Conversations

**Use Case**: Display conversation history in UI

**Query**:
```sql
SELECT id, title, created_at, updated_at, total_tokens
FROM conversations
WHERE user_id = $1
ORDER BY updated_at DESC
LIMIT 50 OFFSET $2;
```

**Index Used**: `idx_conversations_user_updated (user_id, updated_at DESC)`

**Performance**: <10ms for 50 conversations

---

### Pattern 2: Load Conversation Messages

**Use Case**: Reconstruct conversation context for AI

**Query**:
```sql
SELECT id, role, content, sequence, token_count, created_at
FROM messages
WHERE conversation_id = $1
ORDER BY sequence ASC;
```

**Index Used**: `idx_messages_conversation_sequence (conversation_id, sequence ASC)`

**Performance**: <50ms for 50 messages

---

### Pattern 3: Get Last N Messages

**Use Case**: Load recent context for long conversations

**Query**:
```sql
SELECT id, role, content, sequence, token_count, created_at
FROM messages
WHERE conversation_id = $1
ORDER BY sequence DESC
LIMIT 50;
```

**Index Used**: `idx_messages_conversation_sequence (conversation_id, sequence ASC)` - reverse scan

**Performance**: <50ms for 50 messages

---

### Pattern 4: Add Message to Conversation

**Use Case**: Save user or AI message

**Query**:
```sql
-- Get next sequence number
SELECT COALESCE(MAX(sequence), 0) + 1 AS next_sequence
FROM messages
WHERE conversation_id = $1;

-- Insert message
INSERT INTO messages (id, conversation_id, role, content, sequence, token_count, created_at)
VALUES ($1, $2, $3, $4, $5, $6, NOW())
RETURNING *;

-- Update conversation timestamp
UPDATE conversations
SET updated_at = NOW(), total_tokens = total_tokens + $1
WHERE id = $2;
```

**Index Used**: `idx_messages_conversation_sequence` for MAX(sequence) query

**Performance**: <20ms for insert + update

---

### Pattern 5: Create New Conversation

**Use Case**: Start new chat session

**Query**:
```sql
INSERT INTO conversations (id, user_id, title, model, system_prompt, created_at, updated_at)
VALUES ($1, $2, $3, $4, $5, NOW(), NOW())
RETURNING *;
```

**Performance**: <10ms

---

## Data Validation Rules

### Conversation Validation

| Field | Rule | Error Message |
|-------|------|---------------|
| user_id | Must exist in users table | "Invalid user ID" |
| title | Max 500 characters | "Title too long (max 500 characters)" |
| model | Non-empty string | "Model name required" |
| total_tokens | Must be ≥ 0 | "Token count cannot be negative" |

### Message Validation

| Field | Rule | Error Message |
|-------|------|---------------|
| conversation_id | Must exist in conversations table | "Invalid conversation ID" |
| role | Must be system/user/assistant/tool | "Invalid message role" |
| content | Non-empty, max 10,000 chars | "Message content required (max 10,000 characters)" |
| sequence | Must be > 0 and unique per conversation | "Invalid message sequence" |
| token_count | Must be ≥ 0 if provided | "Token count cannot be negative" |

---

## State Transitions

### Conversation Lifecycle

```
┌─────────────┐
│   Created   │  (No messages yet)
│             │
└──────┬──────┘
       │
       │ First message added
       ▼
┌─────────────┐
│   Active    │  (Has messages, can send/receive)
│             │
└──────┬──────┘
       │
       │ [Future: User archives]
       ▼
┌─────────────┐
│  Archived   │  (Read-only, not listed by default)
│             │
└─────────────┘
```

**Note**: Archival is out of scope for v1. All conversations remain active.

### Message Lifecycle

```
┌─────────────┐
│   Created   │  (Immutable - no updates or deletes)
│             │
└─────────────┘
```

**Note**: Messages are immutable in v1. No editing or deletion.

---

## Migration Strategy

### Alembic Migration

**File**: `backend/migrations/versions/002_add_conversations_messages.py`

**Operations**:
1. Create `conversations` table with indexes
2. Create `messages` table with indexes
3. Add foreign key constraints
4. Add check constraints
5. Add unique constraints

**Rollback**:
1. Drop `messages` table (cascade)
2. Drop `conversations` table (cascade)

**Safety**:
- No data loss risk (new tables, no existing data)
- No impact on Phase II tables (users, tasks)
- Can be rolled back cleanly

---

## Performance Considerations

### Index Strategy

1. **Composite indexes** for common query patterns:
   - `(user_id, updated_at DESC)` - list recent conversations
   - `(conversation_id, sequence ASC)` - load messages chronologically

2. **Unique constraints** prevent data corruption:
   - `(conversation_id, sequence)` - no duplicate sequence numbers

3. **Foreign key indexes** for join performance:
   - `user_id` in conversations
   - `conversation_id` in messages

### Query Optimization

1. **Limit result sets**: Always use LIMIT for list queries
2. **Pagination**: Use OFFSET for large result sets
3. **Selective columns**: Only SELECT needed columns
4. **Avoid N+1**: Use JOINs or batch queries when loading related data

### Estimated Storage

- **Conversation**: ~200 bytes per row
- **Message**: ~1KB per row (average)
- **100 conversations × 50 messages**: ~5MB per user
- **10,000 users**: ~50GB total (manageable for Neon PostgreSQL)

---

## Security Considerations

### User Isolation

- All queries MUST filter by `user_id` from JWT token
- Never trust `user_id` from URL or request body
- Enforce at repository layer, not just API layer

### Data Validation

- Validate all inputs before database insertion
- Use Pydantic models for request validation
- Use SQLModel for database validation
- Sanitize user content (prevent SQL injection)

### Audit Trail

- All messages have `created_at` timestamp
- Conversations track `created_at` and `updated_at`
- Token usage tracked per conversation for cost monitoring

---

## Future Enhancements (Out of Scope for v1)

1. **Message Editing**: Allow users to edit their messages
2. **Message Deletion**: Soft delete messages
3. **Conversation Archival**: Mark conversations as archived
4. **Conversation Search**: Full-text search across messages
5. **Conversation Sharing**: Share conversations between users
6. **Message Reactions**: Add emoji reactions to messages
7. **Tool Call Storage**: Separate table for MCP tool calls and results
8. **Conversation Summarization**: Auto-generate conversation summaries
9. **Message Attachments**: Support file uploads in messages
10. **Conversation Export**: Export conversations to JSON/PDF

---

## Summary

This data model provides:

1. ✅ **Stateless architecture** - All context stored in database
2. ✅ **User isolation** - Conversations filtered by user_id
3. ✅ **Performance** - Optimized indexes for common queries
4. ✅ **Scalability** - Supports millions of conversations
5. ✅ **Auditability** - Timestamps and token tracking
6. ✅ **Data integrity** - Foreign keys and constraints
7. ✅ **Backward compatibility** - No changes to Phase II tables

Ready for implementation in Phase 2 (tasks generation).
