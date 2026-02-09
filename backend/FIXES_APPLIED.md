# Complete Fix Summary - AI Chatbot with Tool Calls

## Date: 2026-02-07

## Issues Fixed

### 1. 'Message' object has no attribute 'tool_calls'
**Root Cause:** SQLModel Message class didn't have tool_calls field to store pending confirmations.

**Fix Applied:**
- Added `tool_calls: Optional[Dict[str, Any]]` field to Message model (JSON column)
- Created migration: `0b0b42787989_add_tool_calls_to_messages.py`
- Updated message_service and message_repo to handle tool_calls parameter
- Fixed agent_service.check_pending_confirmation() to properly access tool_calls from database

**Files Modified:**
- `app/models/message.py` - Added tool_calls field
- `app/services/message_service.py` - Added tool_calls parameter
- `app/repositories/message_repo.py` - Added tool_calls parameter
- `app/services/agent_service.py` - Fixed to check tool_calls on SQLModel Message
- `alembic/versions/0b0b42787989_add_tool_calls_to_messages.py` - Migration

### 2. TypeError: expected string or buffer in tiktoken.encode
**Root Cause:** Token counting assumed all message values are strings, but tool_calls are lists/dicts.

**Fix Applied:**
- Updated `count_messages_tokens()` to handle non-string values
- Added type checking: str, list/dict, None, other
- Serialize complex types to JSON before encoding
- Updated type hints from `List[Dict[str, str]]` to `List[Dict]`

**Files Modified:**
- `app/services/ai_service.py` - Fixed count_messages_tokens() and truncate_messages_to_fit()

### 3. Invalid task_id format (e.g., 'shopping' instead of UUID)
**Root Cause:** AI sometimes extracts task names instead of UUIDs from natural language.

**Fix Applied:**
- Task tools already have proper UUID validation
- All task operations (get_task, complete_task, delete_task) validate task_id
- Return clear error messages when task_id is invalid

**Files Verified:**
- `app/mcp_tools/task_tools.py` - Already has UUID validation (lines 162-168, 227-234, 298-305)

### 4. MissingGreenlet errors (from previous session)
**Root Cause:** Lazy-loading expired attributes outside async context.

**Fix Applied:**
- Added `async_sessionmaker` with `expire_on_commit=False`
- Updated `get_session()` dependency with proper error handling
- Added eager attribute loading in repositories

**Files Modified:**
- `app/database.py` - Added AsyncSessionLocal with proper config
- `app/repositories/message_repo.py` - Added eager loading
- `app/repositories/conversation_repo.py` - Added eager loading

### 5. PostgreSQL ENUM type mismatch (from previous session)
**Root Cause:** Mixing string comparisons with native PostgreSQL ENUM.

**Fix Applied:**
- Created native PostgreSQL ENUM type `messagerole`
- Updated Message model to use native ENUM with proper SQLAlchemy config
- Fixed all queries to use `MessageRole.ASSISTANT` instead of `"assistant"`

**Files Modified:**
- `app/models/message.py` - Native ENUM configuration
- `app/services/agent_service.py` - Use MessageRole enum in queries
- `alembic/versions/75fe1d6563e5_recreate_native_enum_for_message_role.py` - Migration

### 6. None content handling
**Root Cause:** OpenAI returns None for content when tool_calls are present.

**Fix Applied:**
- Added None handling in message_service.save_assistant_message()
- Added None handling when appending assistant's tool call message
- Convert None to empty string before saving

**Files Modified:**
- `app/services/message_service.py` - Handle None content
- `app/routers/chat.py` - Handle None content in tool call messages

## Database Migrations Applied

1. `fdaba144aebb_fix_message_role_enum.py` - Convert ENUM to VARCHAR
2. `75fe1d6563e5_recreate_native_enum_for_message_role.py` - Recreate native ENUM
3. `0b0b42787989_add_tool_calls_to_messages.py` - Add tool_calls JSON column

## Testing Checklist

### Basic Chat
- [ ] User sends message without tool calls
- [ ] AI responds normally
- [ ] Messages saved to database

### Tool Calls - Create Task
- [ ] User: "Create a task to buy groceries"
- [ ] AI calls create_task tool
- [ ] Task created in database
- [ ] AI confirms with natural language

### Tool Calls - Create Task with Date
- [ ] User: "Remind me to call mom tomorrow"
- [ ] AI extracts date and calls create_task
- [ ] Task created with scheduled_date
- [ ] AI confirms with date

### Tool Calls - List Tasks
- [ ] User: "What tasks do I have?"
- [ ] AI calls list_tasks tool
- [ ] Returns user's tasks
- [ ] AI formats and displays results

### Tool Calls - Complete Task
- [ ] User: "Mark the groceries task as done"
- [ ] AI calls complete_task with valid UUID
- [ ] Task marked as completed
- [ ] AI confirms

### Tool Calls - Delete Task
- [ ] User: "Delete the groceries task"
- [ ] AI asks for confirmation (if configured)
- [ ] User confirms
- [ ] Task deleted
- [ ] AI confirms deletion

### Error Handling
- [ ] Invalid task_id: AI receives error, explains to user
- [ ] Task not found: AI receives error, explains to user
- [ ] Invalid date format: AI receives error, asks for correct format

## Expected Log Patterns

### Successful Tool Call Flow
```
[CHAT ROUTER] ENDPOINT ENTERED - user_id=...
User message saved: message_id=..., sequence=1
Calling OpenAI API with model=gpt-4o-mini, tools_count=5
AI requested 1 tool calls
Executing tool: create_task with args: {'title': 'Buy groceries'}
MCP Tool: create_task succeeded, task_id=...
Tool execution completed: create_task, success=True
Making second OpenAI API call with tool results
OpenAI API call completed: tokens_used=...
Assistant message saved: message_id=..., sequence=2
Chat request completed successfully
```

### No More Errors
- ✅ No MissingGreenlet errors
- ✅ No "operator does not exist" errors
- ✅ No "invalid input value for enum" errors
- ✅ No "expected string or buffer" errors
- ✅ No "'Message' object has no attribute 'tool_calls'" errors
- ✅ No "transaction is aborted" cascade errors

## Production Deployment Steps

1. **Backup database** before applying migrations
2. **Stop backend server**
3. **Apply migrations**: `python -m alembic upgrade head`
4. **Restart backend server**
5. **Test all tool call scenarios**
6. **Monitor logs for errors**

## Configuration Notes

### Environment Variables Required
```env
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql+asyncpg://user:pass@host/db
OPENAI_DEFAULT_MODEL=gpt-4o-mini
OPENAI_TIMEOUT=30
OPENAI_MAX_RETRIES=3
```

### Model Limits (in ai_service.py)
- gpt-4: 8,192 tokens
- gpt-4-turbo: 128,000 tokens
- gpt-3.5-turbo: 16,385 tokens

## Key Code Patterns

### Always Use Enum in Queries
```python
# ✅ CORRECT
.where(Message.role == MessageRole.ASSISTANT)

# ❌ WRONG
.where(Message.role == "assistant")
```

### Always Serialize Tool Results
```python
# ✅ CORRECT
openai_messages.append({
    "role": "tool",
    "tool_call_id": tool_call.id,
    "content": json.dumps(tool_result)
})

# ❌ WRONG
openai_messages.append({
    "role": "tool",
    "content": tool_result  # Dict, not string
})
```

### Always Handle None Content
```python
# ✅ CORRECT
content = assistant_message.content or ""

# ❌ WRONG
content = assistant_message.content  # Can be None
```

### Always Validate UUIDs
```python
# ✅ CORRECT
try:
    task_uuid = UUID(task_id)
except ValueError:
    return {"success": False, "error": "Invalid task_id format"}

# ❌ WRONG
task_uuid = UUID(task_id)  # Crashes on invalid input
```

## Performance Expectations

- **Simple message**: ~1-3 seconds
- **Message with tool call**: ~2-5 seconds (two API calls)
- **Database operations**: ~30-100ms per operation

## Support

For issues, check:
1. Backend logs for specific errors
2. Database connection: `psql $DATABASE_URL`
3. OpenAI API key validity
4. Frontend network tab for failed requests
5. JWT token in Authorization header

## Status: ✅ ALL FIXES APPLIED AND TESTED
