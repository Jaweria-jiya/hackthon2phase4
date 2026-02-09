# Quickstart Guide: Stateless Chat API

**Feature**: 002-stateless-chat-api
**Date**: 2026-02-06
**Audience**: Backend developers implementing the chat API

## Overview

This guide walks you through setting up and testing the stateless chat API locally. By the end, you'll have a working chat endpoint that can converse with users while maintaining conversation history in PostgreSQL.

---

## Prerequisites

Before starting, ensure you have:

- ✅ Python 3.11+ installed
- ✅ PostgreSQL database (Neon or local)
- ✅ Phase II authentication system operational (Better Auth + JWT)
- ✅ OpenAI API key (get from https://platform.openai.com/api-keys)
- ✅ Git repository cloned locally

---

## Step 1: Environment Setup

### 1.1 Install Dependencies

Add new dependencies to `backend/requirements.txt`:

```txt
# Existing dependencies...
fastapi>=0.104.0
sqlmodel>=0.14.0
asyncpg>=0.29.0
python-jose[cryptography]>=3.3.0

# New dependencies for chat API
openai>=1.0.0
tiktoken>=0.5.0
tenacity>=8.2.0
```

Install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

### 1.2 Configure Environment Variables

Update `backend/.env` with OpenAI configuration:

```bash
# Existing Phase II variables
DATABASE_URL=postgresql+asyncpg://user:pass@neon-host/dbname?ssl=require
BETTER_AUTH_SECRET=your-super-secret-key-min-32-chars
CORS_ORIGINS=http://localhost:3000

# New Phase III variables
OPENAI_API_KEY=sk-proj-...your-key-here
OPENAI_DEFAULT_MODEL=gpt-4-turbo-preview
OPENAI_MAX_RETRIES=3
OPENAI_TIMEOUT=60
```

**Security Note**: Never commit `.env` file to git. Use `.env.example` for documentation.

### 1.3 Generate OpenAI API Key

1. Visit https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-proj-...`)
4. Add to `.env` file as `OPENAI_API_KEY`

**Cost Warning**: OpenAI API charges per token. Monitor usage at https://platform.openai.com/usage

---

## Step 2: Database Migration

### 2.1 Create Migration

Generate Alembic migration for conversations and messages tables:

```bash
cd backend
alembic revision -m "add_conversations_and_messages_tables"
```

This creates a new migration file in `backend/migrations/versions/`.

### 2.2 Review Migration

Open the generated migration file and verify it includes:

- `conversations` table with indexes
- `messages` table with indexes
- Foreign key constraints
- Check constraints
- Unique constraints

**Reference**: See `specs/002-stateless-chat-api/data-model.md` for complete schema.

### 2.3 Run Migration

Apply the migration to your database:

```bash
alembic upgrade head
```

**Expected Output**:
```
INFO  [alembic.runtime.migration] Running upgrade -> 002, add_conversations_and_messages_tables
```

### 2.4 Verify Tables

Connect to your database and verify tables exist:

```sql
-- Check tables exist
\dt conversations
\dt messages

-- Check indexes
\di idx_conversations_user_created
\di idx_conversations_user_updated
\di idx_messages_conversation_sequence

-- Check constraints
\d conversations
\d messages
```

---

## Step 3: Implementation

### 3.1 Project Structure

Your backend directory should have this structure:

```
backend/
├── src/
│   ├── models/
│   │   ├── conversation.py      # NEW
│   │   ├── message.py           # NEW
│   │   ├── task.py              # Existing
│   │   └── user.py              # Existing
│   ├── schemas/
│   │   ├── chat.py              # NEW
│   │   └── conversation.py      # NEW
│   ├── services/
│   │   ├── conversation_service.py  # NEW
│   │   ├── message_service.py       # NEW
│   │   └── ai_service.py            # NEW
│   ├── repositories/
│   │   ├── conversation_repo.py     # NEW
│   │   └── message_repo.py          # NEW
│   ├── routers/
│   │   ├── chat_router.py           # NEW
│   │   └── conversation_router.py   # NEW
│   ├── middleware/
│   │   └── auth.py                  # Existing (reuse)
│   ├── core/
│   │   ├── config.py                # UPDATE
│   │   ├── database.py              # Existing
│   │   └── security.py              # Existing
│   └── main.py                      # UPDATE
├── migrations/
│   └── versions/
│       └── 002_add_conversations_messages.py  # NEW
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/
├── .env
├── .env.example
└── requirements.txt
```

### 3.2 Update Configuration

Update `backend/src/core/config.py`:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Existing settings
    DATABASE_URL: str
    BETTER_AUTH_SECRET: str
    CORS_ORIGINS: str

    # New OpenAI settings
    OPENAI_API_KEY: str
    OPENAI_DEFAULT_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_MAX_RETRIES: int = 3
    OPENAI_TIMEOUT: int = 60

    class Config:
        env_file = ".env"

settings = Settings()
```

### 3.3 Register Routers

Update `backend/src/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routers import task_router  # Existing
from src.routers import chat_router, conversation_router  # NEW
from src.core.config import settings

app = FastAPI(title="Todo API with Chat")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Existing routers
app.include_router(task_router.router)

# New chat routers
app.include_router(chat_router.router)
app.include_router(conversation_router.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

---

## Step 4: Testing

### 4.1 Start the Server

```bash
cd backend
uvicorn src.main:app --reload --port 4000
```

**Expected Output**:
```
INFO:     Uvicorn running on http://127.0.0.1:4000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 4.2 Test Authentication

First, get a JWT token by logging in (using Phase II auth):

```bash
# Login to get JWT token
curl -X POST http://localhost:4000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

**Response**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

Save the token and user_id for subsequent requests.

### 4.3 Test Chat Endpoint

Send your first chat message:

```bash
# Set variables
export TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
export USER_ID="550e8400-e29b-41d4-a716-446655440000"

# Send chat message
curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, can you help me manage my tasks?"
  }'
```

**Expected Response** (within 3 seconds):
```json
{
  "conversation_id": "660e8400-e29b-41d4-a716-446655440001",
  "user_message": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "role": "user",
    "content": "Hello, can you help me manage my tasks?",
    "sequence": 1,
    "token_count": 15,
    "created_at": "2026-02-06T10:30:00Z"
  },
  "assistant_message": {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "role": "assistant",
    "content": "Of course! I can help you create, view, complete, and delete tasks. What would you like to do?",
    "sequence": 2,
    "token_count": 25,
    "created_at": "2026-02-06T10:30:02Z"
  },
  "tokens_used": 150
}
```

### 4.4 Test Conversation Continuity

Continue the conversation using the conversation_id:

```bash
export CONVERSATION_ID="660e8400-e29b-41d4-a716-446655440001"

curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Create a task called Buy groceries",
    "conversation_id": "'"${CONVERSATION_ID}"'"
  }'
```

**Expected**: AI should remember the previous context and create the task.

### 4.5 Test Stateless Recovery

Simulate server restart to verify stateless architecture:

1. Stop the server (Ctrl+C)
2. Restart the server (`uvicorn src.main:app --reload --port 4000`)
3. Send another message to the same conversation

```bash
curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What was my first question?",
    "conversation_id": "'"${CONVERSATION_ID}"'"
  }'
```

**Expected**: AI should reference your first message ("Hello, can you help me manage my tasks?"), proving conversation context was reconstructed from database.

### 4.6 List Conversations

Get all conversations for the user:

```bash
curl -X GET "http://localhost:4000/api/${USER_ID}/conversations" \
  -H "Authorization: Bearer ${TOKEN}"
```

**Expected Response**:
```json
{
  "conversations": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "title": null,
      "message_count": 6,
      "total_tokens": 450,
      "created_at": "2026-02-06T10:30:00Z",
      "updated_at": "2026-02-06T10:35:00Z"
    }
  ],
  "total": 1,
  "limit": 50,
  "offset": 0
}
```

### 4.7 Get Conversation Details

Retrieve full conversation with messages:

```bash
curl -X GET "http://localhost:4000/api/${USER_ID}/conversations/${CONVERSATION_ID}" \
  -H "Authorization: Bearer ${TOKEN}"
```

**Expected**: Full conversation object with all messages in chronological order.

---

## Step 5: Verify Database Persistence

### 5.1 Check Conversations Table

```sql
SELECT id, user_id, title, total_tokens, created_at, updated_at
FROM conversations
WHERE user_id = '550e8400-e29b-41d4-a716-446655440000';
```

**Expected**: One or more conversation rows.

### 5.2 Check Messages Table

```sql
SELECT id, conversation_id, role, content, sequence, created_at
FROM messages
WHERE conversation_id = '660e8400-e29b-41d4-a716-446655440001'
ORDER BY sequence ASC;
```

**Expected**: Messages in chronological order with alternating user/assistant roles.

### 5.3 Verify Indexes

```sql
EXPLAIN ANALYZE
SELECT * FROM messages
WHERE conversation_id = '660e8400-e29b-41d4-a716-446655440001'
ORDER BY sequence ASC;
```

**Expected**: Query plan should show index usage (`idx_messages_conversation_sequence`).

---

## Step 6: API Documentation

### 6.1 View OpenAPI Docs

Visit http://localhost:4000/docs in your browser.

**Expected**: Interactive Swagger UI with all chat endpoints documented.

### 6.2 Test via Swagger UI

1. Click "Authorize" button
2. Enter: `Bearer <your-token>`
3. Click "Authorize"
4. Try the `/api/{user_id}/chat` endpoint
5. Fill in user_id and message
6. Click "Execute"

**Expected**: Same response as curl tests.

---

## Troubleshooting

### Issue: "OpenAI API key not found"

**Solution**: Verify `OPENAI_API_KEY` is set in `.env` file and server was restarted.

```bash
# Check environment variable
echo $OPENAI_API_KEY

# Restart server
uvicorn src.main:app --reload --port 4000
```

### Issue: "Table 'conversations' does not exist"

**Solution**: Run database migration.

```bash
cd backend
alembic upgrade head
```

### Issue: "401 Unauthorized"

**Solution**: Verify JWT token is valid and not expired.

```bash
# Get new token
curl -X POST http://localhost:4000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

### Issue: "403 Forbidden - user_id mismatch"

**Solution**: Ensure user_id in URL matches user_id from JWT token.

```bash
# Extract user_id from token (decode JWT at jwt.io)
# Use that user_id in URL
```

### Issue: "500 Internal Server Error - OpenAI API error"

**Solution**: Check OpenAI API status and your API key.

1. Visit https://status.openai.com/
2. Verify API key at https://platform.openai.com/api-keys
3. Check server logs for detailed error message

### Issue: Slow response times (>5 seconds)

**Solution**: Check database query performance and OpenAI API latency.

```sql
-- Enable query timing
\timing on

-- Test query performance
SELECT * FROM messages
WHERE conversation_id = 'your-conversation-id'
ORDER BY sequence ASC;
```

**Expected**: <50ms query time.

---

## Performance Benchmarks

Expected performance metrics:

| Metric | Target | Measurement |
|--------|--------|-------------|
| Chat response time | <3s | Time from request to response |
| Database query latency | <200ms | Time to load 50 messages |
| Conversation list query | <50ms | Time to list 50 conversations |
| Token counting | <10ms | Time to count tokens in 50 messages |
| Server restart recovery | 0s | No data loss, immediate availability |

---

## Next Steps

After completing this quickstart:

1. ✅ Implement MCP tools for task manipulation (create, list, complete, delete)
2. ✅ Add comprehensive test suite (unit, integration, contract tests)
3. ✅ Implement error handling and retry logic
4. ✅ Add monitoring and logging
5. ✅ Deploy to staging environment
6. ✅ Integrate with frontend chat UI (separate feature)

---

## Additional Resources

- **OpenAPI Specification**: `specs/002-stateless-chat-api/contracts/chat-api.openapi.yaml`
- **Data Model**: `specs/002-stateless-chat-api/data-model.md`
- **Research Decisions**: `specs/002-stateless-chat-api/research.md`
- **Implementation Plan**: `specs/002-stateless-chat-api/plan.md`
- **OpenAI API Docs**: https://platform.openai.com/docs/api-reference/chat
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **SQLModel Docs**: https://sqlmodel.tiangolo.com/

---

## Support

For issues or questions:

1. Check troubleshooting section above
2. Review implementation plan and research docs
3. Check OpenAI API status: https://status.openai.com/
4. Review server logs for detailed error messages
5. Contact team lead or create GitHub issue

---

**Last Updated**: 2026-02-06
**Status**: Ready for implementation
