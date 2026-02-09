# Data Model: AI-Native Todo Chatbot

**Feature**: 004-ai-chatbot
**Date**: 2026-02-05
**Status**: Complete

## Overview

This document defines the database schema for Phase III chat functionality. All new tables integrate with existing Phase II schema without modifications.

## Entity Relationship Diagram

```
┌─────────────┐
│   users     │ (Phase II - existing)
│─────────────│
│ id (PK)     │
│ email       │
│ password    │
│ created_at  │
└──────┬──────┘
       │
       │ 1:N
       │
       ├──────────────────────────────┐
       │                              │
       ▼                              ▼
┌─────────────┐              ┌─────────────┐
│    tasks    │              │conversations│ (Phase III - new)
│─────────────│              │─────────────│
│ id (PK)     │              │ id (PK)     │
│ user_id (FK)│              │ user_id (FK)│
│ title       │              │ title       │
│ description │              │ created_at  │
│ completed   │              │ updated_at  │
│ created_at  │              └──────┬──────┘
│ updated_at  │                     │
└─────────────┘                     │ 1:N
(Phase II)                          │
                                    ▼
                             ┌─────────────┐
                             │  messages   │ (Phase III - new)
                             │─────────────│
                             │ id (PK)     │
                             │ conv_id (FK)│
                             │ role        │
                             │ content     │
                             │ tool_calls  │
                             │ tool_results│
                             │ created_at  │
                             └─────────────┘
```

## Existing Entities (Phase II - No Changes)

### users
**Purpose**: User accounts and authentication

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique user identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User email address |
| password_hash | VARCHAR(255) | NOT NULL | Hashed password (bcrypt) |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Account creation time |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `email`

---

### tasks
**Purpose**: Todo items managed by users

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique task identifier |
| user_id | INTEGER | FOREIGN KEY (users.id), NOT NULL | Task owner |
| title | VARCHAR(255) | NOT NULL | Task title |
| description | TEXT | NULLABLE | Task description |
| completed | BOOLEAN | NOT NULL, DEFAULT FALSE | Completion status |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Task creation time |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last update time |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `user_id`
- COMPOSITE INDEX on `(user_id, completed)` for filtered queries

---

## New Entities (Phase III)

### conversations
**Purpose**: Chat conversation sessions between user and AI agent

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique conversation identifier |
| user_id | INTEGER | FOREIGN KEY (users.id), NOT NULL | Conversation owner |
| title | VARCHAR(255) | NULLABLE | Auto-generated from first message |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Conversation start time |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last message time |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `user_id`
- COMPOSITE INDEX on `(user_id, updated_at DESC)` for conversation list

**Constraints**:
- FOREIGN KEY `user_id` REFERENCES `users(id)` ON DELETE CASCADE
- CHECK: `title` length <= 255 characters

**Business Rules**:
- Title auto-generated from first user message (truncated to 50 chars)
- `updated_at` updated on every new message
- Soft delete not implemented (hard delete on user request)

---

### messages
**Purpose**: Individual messages within a conversation

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique message identifier |
| conversation_id | UUID | FOREIGN KEY (conversations.id), NOT NULL | Parent conversation |
| role | ENUM | NOT NULL | Message sender: 'user', 'assistant', 'system' |
| content | TEXT | NOT NULL | Message text content |
| tool_calls | JSONB | NULLABLE | MCP tool invocations (if any) |
| tool_results | JSONB | NULLABLE | MCP tool responses (if any) |
| created_at | TIMESTAMP(6) | NOT NULL, DEFAULT NOW() | Message timestamp (microsecond precision) |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `conversation_id`
- COMPOSITE INDEX on `(conversation_id, created_at ASC)` for chronological ordering

**Constraints**:
- FOREIGN KEY `conversation_id` REFERENCES `conversations(id)` ON DELETE CASCADE
- CHECK: `role` IN ('user', 'assistant', 'system')
- CHECK: `content` length > 0

**JSONB Schema for tool_calls**:
```json
[
  {
    "tool_name": "create_task",
    "tool_input": {
      "title": "Buy milk",
      "description": "Get 2% milk from store"
    },
    "tool_call_id": "call_abc123"
  }
]
```

**JSONB Schema for tool_results**:
```json
[
  {
    "tool_call_id": "call_abc123",
    "tool_name": "create_task",
    "tool_output": {
      "success": true,
      "task": {
        "id": 42,
        "title": "Buy milk",
        "completed": false
      }
    }
  }
]
```

**Business Rules**:
- Messages ordered chronologically within conversation
- Microsecond precision prevents ordering ambiguity
- Tool calls/results stored for audit trail and debugging
- System messages used for internal events (e.g., "Conversation started")

---

## Database Migrations

### Migration 001: Create conversations table

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_user_updated ON conversations(user_id, updated_at DESC);
```

### Migration 002: Create messages table

```sql
CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system');

CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role message_role NOT NULL,
    content TEXT NOT NULL CHECK (length(content) > 0),
    tool_calls JSONB,
    tool_results JSONB,
    created_at TIMESTAMP(6) NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at ASC);
```

---

## SQLModel Definitions

### Conversation Model

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: int = Field(foreign_key="users.id", nullable=False, index=True)
    title: Optional[str] = Field(max_length=255, nullable=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation")
```

### Message Model

```python
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", nullable=False, index=True)
    role: MessageRole = Field(nullable=False)
    content: str = Field(nullable=False)
    tool_calls: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    tool_results: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")
```

---

## Query Patterns

### Load Conversation Context (Last 20 Messages)

```python
async def load_conversation_context(conversation_id: UUID, limit: int = 20):
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = await session.exec(query)
    return list(reversed(messages.all()))  # Chronological order
```

### List User Conversations

```python
async def list_user_conversations(user_id: int, limit: int = 50):
    query = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
    )
    return await session.exec(query)
```

### Create Message and Update Conversation

```python
async def create_message(conversation_id: UUID, role: MessageRole, content: str):
    # Create message
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    session.add(message)

    # Update conversation timestamp
    conversation = await session.get(Conversation, conversation_id)
    conversation.updated_at = datetime.utcnow()

    await session.commit()
    return message
```

---

## Data Retention and Cleanup

### Retention Policy
- Conversations retained indefinitely (user-controlled deletion)
- No automatic cleanup or archival
- User can delete conversations via UI (future feature)

### Cascade Deletes
- Deleting user → deletes all conversations → deletes all messages
- Deleting conversation → deletes all messages
- Deleting task → no impact on conversations (tasks referenced by ID only)

---

## Performance Considerations

### Index Strategy
- Composite indexes for common query patterns
- JSONB columns for flexible tool data storage
- UUID for globally unique identifiers (distributed system ready)

### Query Optimization
- Limit context loading to last N messages (default 20)
- Use connection pooling (existing in Phase II)
- Consider read replicas for high traffic (future scaling)

### Storage Estimates
- Average message: ~500 bytes (text + metadata)
- 10,000 users × 50 conversations × 30 messages = 15M messages
- Storage: 15M × 500 bytes = 7.5 GB (manageable)

---

## Validation Rules

### Conversation
- `title`: Max 255 characters, nullable
- `user_id`: Must exist in users table

### Message
- `content`: Non-empty string
- `role`: Must be 'user', 'assistant', or 'system'
- `conversation_id`: Must exist in conversations table
- `tool_calls`: Valid JSON if present
- `tool_results`: Valid JSON if present

---

## Security Considerations

### User Isolation
- All queries filter by authenticated user_id
- Conversations table has user_id foreign key
- No cross-user conversation access possible

### Data Sanitization
- Message content sanitized before storage (XSS prevention)
- Tool calls/results validated against JSON schema
- No raw SQL in message content

---

## Future Enhancements

### Potential Additions (Not in Scope)
- Conversation sharing (share_token column)
- Message reactions (reactions table)
- Conversation folders/tags (tags table)
- Message search (full-text search index)
- Conversation export (JSON export endpoint)

These are not part of Phase III Spec 1 but documented for future reference.
