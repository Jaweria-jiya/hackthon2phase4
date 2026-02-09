# Quickstart: AI-Native Todo Chatbot

**Feature**: 004-ai-chatbot
**Date**: 2026-02-05
**Status**: Complete

## Overview

This guide provides step-by-step instructions for setting up, developing, and testing the Phase III AI Chatbot feature.

## Prerequisites

### Required Software
- Node.js 18+ (for Next.js frontend)
- Python 3.11+ (for FastAPI backend)
- PostgreSQL client (for database access)
- Git (for version control)

### Existing Phase II Setup
- Phase II Todo application fully functional
- Better Auth configured and working
- Neon PostgreSQL database accessible
- JWT authentication working

### New Dependencies

**Frontend**:
```bash
npm install @openai/chatkit
```

**Backend**:
```bash
pip install openai-agents-sdk mcp-sdk
```

## Environment Setup

### Frontend Environment Variables

Add to `frontend/.env.local`:
```env
# Existing Phase II variables
BETTER_AUTH_SECRET=<your-secret>
NEXT_PUBLIC_API_URL=http://localhost:4000

# New Phase III variables
NEXT_PUBLIC_CHAT_ENABLED=true
```

### Backend Environment Variables

Add to `backend/.env`:
```env
# Existing Phase II variables
BETTER_AUTH_SECRET=<same-secret-as-frontend>
DATABASE_URL=postgresql+asyncpg://user:pass@neon-host/dbname?ssl=require
CORS_ORIGINS=http://localhost:3000

# New Phase III variables
OPENAI_API_KEY=<your-openai-api-key>
CHAT_CONTEXT_LIMIT=20
```

## Database Setup

### Run Migrations

```bash
# Navigate to backend directory
cd backend

# Run Alembic migrations
alembic upgrade head
```

### Verify Tables Created

```sql
-- Connect to Neon database
psql $DATABASE_URL

-- Check tables exist
\dt

-- Should see:
-- users (existing)
-- tasks (existing)
-- conversations (new)
-- messages (new)

-- Verify indexes
\di

-- Should see conversation and message indexes
```

## Development Workflow

### 1. Start Backend Server

```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn src.main:app --reload --port 4000
```

**Verify backend running**:
```bash
curl http://localhost:4000/health
# Expected: {"status": "ok"}
```

### 2. Start Frontend Server

```bash
cd frontend
npm run dev
```

**Verify frontend running**:
- Open http://localhost:3000
- Should see Phase II dashboard

### 3. Access Chat Interface

Navigate to: http://localhost:3000/chat

**Expected behavior**:
- Redirects to login if not authenticated
- Shows empty chat interface if authenticated
- Displays "Start a conversation" message

## Testing the Feature

### Manual Testing Checklist

#### Test 1: Create Task via Chat
1. Navigate to `/chat`
2. Type: "Create a task to buy milk"
3. Press Enter
4. **Expected**:
   - Message appears in chat
   - AI responds with confirmation
   - Task created in database
5. Navigate to `/dashboard`
6. **Expected**: Task "buy milk" appears in list

#### Test 2: List Tasks via Chat
1. In chat, type: "Show me my tasks"
2. **Expected**:
   - AI lists all tasks with IDs
   - Format: "1. Buy milk (incomplete)"

#### Test 3: Complete Task via Chat
1. Type: "Mark task 1 as complete"
2. **Expected**:
   - AI confirms completion
   - Task status updated in database
3. Refresh dashboard
4. **Expected**: Task shows as completed

#### Test 4: Conversation Persistence
1. Create a task via chat
2. Note the conversation_id in URL
3. Refresh browser (F5)
4. **Expected**:
   - Conversation history loads
   - Previous messages visible
   - Can continue conversation

#### Test 5: Server Restart
1. Create a conversation
2. Stop backend server (Ctrl+C)
3. Restart backend server
4. Send new message in chat
5. **Expected**:
   - Conversation context preserved
   - AI remembers previous messages
   - No errors

#### Test 6: Backward Compatibility
1. Use Phase II dashboard to create task
2. Switch to chat interface
3. Type: "Show my tasks"
4. **Expected**: Task created via dashboard appears in chat
5. Create task via chat
6. Switch to dashboard
7. **Expected**: Task created via chat appears in dashboard

### Automated Testing

#### Run Backend Tests
```bash
cd backend
pytest tests/mcp/ -v
pytest tests/integration/test_chat.py -v
```

#### Run Frontend Tests
```bash
cd frontend
npm test -- --testPathPattern=chat
npm run test:e2e -- --spec=chat.spec.ts
```

## Troubleshooting

### Issue: Chat endpoint returns 401 Unauthorized

**Cause**: JWT token not attached or invalid

**Solution**:
1. Check Better Auth session exists: `console.log(session)`
2. Verify JWT in request headers (browser DevTools → Network)
3. Ensure `BETTER_AUTH_SECRET` matches in frontend and backend

### Issue: AI doesn't call MCP tools

**Cause**: Tool registration failed or OpenAI API key invalid

**Solution**:
1. Check backend logs for tool registration errors
2. Verify `OPENAI_API_KEY` is set correctly
3. Test OpenAI API directly: `curl https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"`

### Issue: Conversation context not loading

**Cause**: Database query failing or index missing

**Solution**:
1. Check database logs for query errors
2. Verify indexes exist: `\di` in psql
3. Run migrations again: `alembic upgrade head`

### Issue: ChatKit UI not rendering

**Cause**: Missing dependency or import error

**Solution**:
1. Verify ChatKit installed: `npm list @openai/chatkit`
2. Check browser console for errors
3. Ensure `"use client"` directive in ChatWindow.tsx

### Issue: Tasks created via chat don't appear in dashboard

**Cause**: Phase II endpoint not being called correctly

**Solution**:
1. Check MCP tool implementation calls correct endpoint
2. Verify JWT passed to Phase II endpoint
3. Check backend logs for Phase II endpoint errors

## Performance Monitoring

### Key Metrics to Track

1. **Chat Response Time**
   - Target: <2 seconds (p95)
   - Measure: Time from user message to AI response

2. **Context Load Time**
   - Target: <500ms
   - Measure: Time to load last 20 messages from database

3. **Tool Execution Time**
   - Target: <1 second per tool
   - Measure: Time from tool call to tool result

### Monitoring Commands

```bash
# Backend logs
tail -f backend/logs/app.log | grep "chat_endpoint"

# Database query performance
psql $DATABASE_URL -c "SELECT * FROM pg_stat_statements WHERE query LIKE '%messages%' ORDER BY mean_exec_time DESC LIMIT 10;"

# Frontend performance (browser console)
performance.getEntriesByType('navigation')[0].duration
```

## Development Tips

### Hot Reload

Both frontend and backend support hot reload:
- Frontend: Changes to `.tsx` files reload automatically
- Backend: `--reload` flag reloads on `.py` file changes

### Debugging

**Backend**:
```python
# Add breakpoint in code
import pdb; pdb.set_trace()

# Or use logging
import logging
logger = logging.getLogger(__name__)
logger.info(f"Conversation context: {messages}")
```

**Frontend**:
```typescript
// Use browser DevTools
console.log('Chat state:', chatState)
debugger; // Pauses execution
```

### Database Inspection

```bash
# View recent conversations
psql $DATABASE_URL -c "SELECT id, user_id, title, updated_at FROM conversations ORDER BY updated_at DESC LIMIT 10;"

# View recent messages
psql $DATABASE_URL -c "SELECT conversation_id, role, content, created_at FROM messages ORDER BY created_at DESC LIMIT 20;"

# Check tool calls
psql $DATABASE_URL -c "SELECT content, tool_calls, tool_results FROM messages WHERE tool_calls IS NOT NULL LIMIT 5;"
```

## Next Steps

After verifying the feature works:

1. **Run `/sp.tasks`** to generate implementation tasks
2. **Implement in phases**:
   - Phase 1: Database schema and models
   - Phase 2: MCP tools and backend endpoint
   - Phase 3: Frontend components and ChatKit integration
3. **Integration testing** with full user flows
4. **Performance testing** under load
5. **Deploy with feature flag** for gradual rollout

## Common Commands Reference

```bash
# Start development environment
npm run dev          # Frontend (from frontend/)
uvicorn src.main:app --reload  # Backend (from backend/)

# Run tests
npm test             # Frontend tests
pytest               # Backend tests

# Database operations
alembic upgrade head # Run migrations
alembic downgrade -1 # Rollback last migration
psql $DATABASE_URL   # Connect to database

# Logs
tail -f backend/logs/app.log  # Backend logs
# Frontend logs in browser console
```

## Support

For issues or questions:
1. Check this quickstart guide
2. Review constitution.md for principles
3. Check spec.md for requirements
4. Review plan.md for architecture decisions
5. Consult team lead or create GitHub issue
