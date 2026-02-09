# Quickstart Guide - Agent Reasoning Layer

**Feature**: 005-openai-agents-sdk
**Date**: 2026-02-06
**Estimated Setup Time**: 15 minutes

---

## Overview

This guide will help you set up and test the Agent Reasoning Layer, which enables natural language task management through conversational AI.

---

## Prerequisites

Before starting, ensure you have:

- ✅ **SPEC 2 (Stateless Chat API)** deployed and working
- ✅ **SPEC 3 (MCP Tools)** implemented and tested
- ✅ **OpenAI API key** with GPT-4 access
- ✅ **Python 3.11+** installed
- ✅ **PostgreSQL database** running (Neon or local)
- ✅ **Backend server** running on http://localhost:4000

---

## Step 1: Configure OpenAI API Key

The OpenAI API key should already be configured from SPEC 2, but verify it's set:

```bash
# Check .env file
cd backend
cat .env | grep OPENAI_API_KEY
```

**Expected Output**:
```
OPENAI_API_KEY=sk-...your-key-here...
```

If not set, add it to `.env`:
```bash
echo "OPENAI_API_KEY=sk-your-openai-api-key" >> .env
```

---

## Step 2: Create System Prompt

Create the agent's system prompt that defines its personality and behavior:

```bash
# Create prompts directory
mkdir -p backend/app/prompts

# Create system prompt file
cat > backend/app/prompts/system_prompt.txt << 'EOF'
You are a helpful task management assistant. Your role is to help users manage their todo tasks through natural conversation.

Available Tools:
- create_task: Use when user wants to add, create, or make a new task
- list_tasks: Use when user wants to see, show, list, or view their tasks
- update_task: Use when user wants to change, modify, edit, or update a task
- delete_task: Use when user wants to delete, remove, or get rid of a task
- complete_task: Use when user wants to mark a task as done, complete, or finish it

Guidelines:
1. Always confirm before deleting tasks by asking "Are you sure?"
2. When user intent is ambiguous, ask clarifying questions
3. Provide natural, conversational responses
4. Never hallucinate task data - only use information from tool results
5. When listing tasks, format them in a readable way
6. Be helpful and friendly, but concise

Natural Language Patterns:
- "Add a task" / "Create a task" / "Remind me to" → create_task
- "Show my tasks" / "What do I need to do" / "List tasks" → list_tasks
- "Mark as done" / "Complete the task" / "Finish" → complete_task
- "Delete" / "Remove" / "Get rid of" → delete_task (requires confirmation)
- "Change" / "Update" / "Modify" / "Edit" → update_task

Remember: Always be helpful, clear, and never make up information about tasks.
EOF
```

---

## Step 3: Implement Agent Service

Create the agent service that orchestrates OpenAI API calls and tool execution:

```bash
# Create agent service file
cat > backend/app/services/agent_service.py << 'EOF'
"""Agent service for natural language task management."""
from typing import Dict, Any, Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
import json
import logging

from app.services.ai_service import openai_service
from app.services.conversation_service import conversation_service
from app.services.message_service import message_service
from app.mcp_tools.registry import get_tool_schemas
from app.mcp_tools.task_tools import task_tools
from app.models.message import Message

logger = logging.getLogger(__name__)


class AgentService:
    """Service for AI agent with natural language understanding."""

    def __init__(self):
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self) -> str:
        """Load system prompt from file."""
        try:
            with open("app/prompts/system_prompt.txt", "r") as f:
                return f.read().strip()
        except FileNotFoundError:
            logger.warning("System prompt file not found, using default")
            return "You are a helpful task management assistant."

    async def check_pending_confirmation(
        self,
        session: AsyncSession,
        conversation_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """Check if there's a pending confirmation in the conversation."""
        result = await session.exec(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .where(Message.role == "assistant")
            .order_by(Message.sequence.desc())
            .limit(1)
        )
        last_message = result.first()

        if last_message and last_message.tool_calls:
            tool_calls_data = last_message.tool_calls
            if isinstance(tool_calls_data, dict) and tool_calls_data.get("pending_confirmation"):
                return tool_calls_data

        return None

    async def execute_tool(
        self,
        session: AsyncSession,
        user_id: UUID,
        function_name: str,
        function_args: dict
    ) -> dict:
        """Execute an MCP tool function."""
        if function_name == "create_task":
            return await task_tools.create_task(
                session=session,
                user_id=user_id,
                title=function_args.get("title"),
                description=function_args.get("description"),
                scheduled_date=function_args.get("scheduled_date")
            )
        elif function_name == "list_tasks":
            return await task_tools.list_tasks(
                session=session,
                user_id=user_id,
                completed=function_args.get("completed")
            )
        elif function_name == "get_task":
            return await task_tools.get_task(
                session=session,
                user_id=user_id,
                task_id=function_args.get("task_id")
            )
        elif function_name == "complete_task":
            return await task_tools.complete_task(
                session=session,
                user_id=user_id,
                task_id=function_args.get("task_id")
            )
        elif function_name == "delete_task":
            return await task_tools.delete_task(
                session=session,
                user_id=user_id,
                task_id=function_args.get("task_id")
            )
        else:
            return {
                "success": False,
                "error": f"Unknown tool function: {function_name}"
            }


# Singleton instance
agent_service = AgentService()
EOF
```

---

## Step 4: Test Agent Service

Test the agent service with a simple conversation:

```bash
cd backend

# Create test script
cat > test_agent.py << 'EOF'
import asyncio
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import engine
from app.services.agent_service import agent_service

async def test_agent():
    # Test user ID (use your actual test user ID)
    user_id = UUID('550e8400-e29b-41d4-a716-446655440000')

    async with AsyncSession(engine) as session:
        # Test system prompt loading
        print(f"System Prompt Loaded: {len(agent_service.system_prompt)} characters")
        print(f"First 100 chars: {agent_service.system_prompt[:100]}...")

        # Test tool execution
        print("\nTesting create_task tool...")
        result = await agent_service.execute_tool(
            session=session,
            user_id=user_id,
            function_name="create_task",
            function_args={"title": "Test agent integration", "description": "Testing agent service"}
        )
        print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(test_agent())
EOF

# Run test
python test_agent.py
```

**Expected Output**:
```
System Prompt Loaded: 1234 characters
First 100 chars: You are a helpful task management assistant. Your role is to help users manage their...

Testing create_task tool...
Result: {'success': True, 'task': {'id': '...', 'title': 'Test agent integration', ...}}
```

---

## Step 5: Test Natural Language Interaction

Test the agent with natural language via the existing chat endpoint:

```bash
# Get JWT token (replace with your actual token)
export JWT_TOKEN="your-jwt-token-here"
export USER_ID="550e8400-e29b-41d4-a716-446655440000"

# Test 1: Create a task
curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${JWT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Add a task to buy groceries tomorrow"
  }'
```

**Expected Response**:
```json
{
  "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "user_message": {
    "id": "...",
    "role": "user",
    "content": "Add a task to buy groceries tomorrow",
    "sequence": 1,
    "token_count": 12,
    "created_at": "2026-02-06T12:00:00Z"
  },
  "assistant_message": {
    "id": "...",
    "role": "assistant",
    "content": "I've created a task for you to buy groceries, scheduled for tomorrow.",
    "sequence": 2,
    "token_count": 28,
    "created_at": "2026-02-06T12:00:02Z"
  },
  "tokens_used": 450
}
```

```bash
# Test 2: List tasks (use conversation_id from previous response)
curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${JWT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me my tasks",
    "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
  }'
```

**Expected Response**:
```json
{
  "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "assistant_message": {
    "content": "Here are your tasks:\n\n1. Buy groceries (scheduled for tomorrow)\n\nYou have 1 task total."
  }
}
```

---

## Step 6: Test Confirmation Flow

Test the confirmation flow for destructive operations:

```bash
# Test 3: Request deletion (should ask for confirmation)
curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${JWT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Delete the groceries task",
    "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
  }'
```

**Expected Response**:
```json
{
  "assistant_message": {
    "content": "Are you sure you want to delete the 'Buy groceries' task? This action cannot be undone."
  }
}
```

```bash
# Test 4: Confirm deletion
curl -X POST "http://localhost:4000/api/${USER_ID}/chat" \
  -H "Authorization: Bearer ${JWT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Yes, delete it",
    "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7"
  }'
```

**Expected Response**:
```json
{
  "assistant_message": {
    "content": "I've deleted the 'Buy groceries' task."
  }
}
```

---

## Step 7: Verify Database State

Check that the agent properly persists conversation state:

```bash
# Connect to database and verify
python << 'EOF'
import asyncio
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import engine
from app.models.conversation import Conversation
from app.models.message import Message
from uuid import UUID

async def verify():
    user_id = UUID('550e8400-e29b-41d4-a716-446655440000')

    async with AsyncSession(engine) as session:
        # Check conversations
        result = await session.exec(
            select(Conversation).where(Conversation.user_id == user_id)
        )
        conversations = result.all()
        print(f"Total conversations: {len(conversations)}")

        if conversations:
            conv = conversations[0]
            print(f"Conversation ID: {conv.id}")
            print(f"Total tokens: {conv.total_tokens}")

            # Check messages
            result = await session.exec(
                select(Message).where(Message.conversation_id == conv.id)
            )
            messages = result.all()
            print(f"Total messages: {len(messages)}")

            for msg in messages:
                print(f"  [{msg.role}] {msg.content[:50]}...")

asyncio.run(verify())
EOF
```

**Expected Output**:
```
Total conversations: 1
Conversation ID: 7c9e6679-7425-40de-944b-e07fc1f90ae7
Total tokens: 1250
Total messages: 8
  [user] Add a task to buy groceries tomorrow...
  [assistant] I've created a task for you to buy groceries...
  [user] Show me my tasks...
  [assistant] Here are your tasks:...
  [user] Delete the groceries task...
  [assistant] Are you sure you want to delete the 'Buy groce...
  [user] Yes, delete it...
  [assistant] I've deleted the 'Buy groceries' task....
```

---

## Troubleshooting

### Issue: "System prompt file not found"

**Solution**:
```bash
# Verify file exists
ls -la backend/app/prompts/system_prompt.txt

# If missing, recreate it (see Step 2)
```

### Issue: "OpenAI API error: Invalid API key"

**Solution**:
```bash
# Check API key is set
echo $OPENAI_API_KEY

# Verify in .env file
cat backend/.env | grep OPENAI_API_KEY

# Test API key directly
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

### Issue: "Agent doesn't understand natural language"

**Solution**:
- Check system prompt is loaded correctly
- Verify tool descriptions in `mcp_tools/registry.py`
- Try more explicit phrasing: "Create a task called X"
- Check OpenAI API logs for function calling behavior

### Issue: "Confirmation flow not working"

**Solution**:
- Verify `tool_calls` field in messages table supports JSONB
- Check agent service `check_pending_confirmation` logic
- Ensure destructive operations set `pending_confirmation: true`

### Issue: "Tools not being called"

**Solution**:
```bash
# Verify tool schemas are registered
python << 'EOF'
from app.mcp_tools.registry import get_tool_schemas
tools = get_tool_schemas()
print(f"Registered tools: {len(tools)}")
for tool in tools:
    print(f"  - {tool['function']['name']}")
EOF
```

---

## Testing Checklist

Use this checklist to verify the agent is working correctly:

- [ ] System prompt loads successfully
- [ ] Agent service initializes without errors
- [ ] Can create tasks via natural language
- [ ] Can list tasks via natural language
- [ ] Can complete tasks via natural language
- [ ] Can update tasks via natural language
- [ ] Can delete tasks via natural language
- [ ] Confirmation flow works for deletions
- [ ] Conversation state persists in database
- [ ] Multi-turn conversations maintain context
- [ ] Token usage is tracked correctly
- [ ] Error messages are user-friendly
- [ ] User isolation is enforced

---

## Next Steps

Once the quickstart is complete:

1. **Enhance System Prompt**: Customize the agent's personality and behavior
2. **Add More Examples**: Expand natural language pattern recognition
3. **Implement Ambiguity Resolution**: Handle unclear user intent
4. **Add Confirmation Timeouts**: Expire pending confirmations after 5 minutes
5. **Monitor Token Usage**: Set up alerts for high token consumption
6. **Test Edge Cases**: Invalid inputs, long conversations, concurrent requests
7. **Deploy to Production**: Configure environment variables and monitoring

---

## Quick Reference

### Environment Variables
```bash
OPENAI_API_KEY=sk-...           # OpenAI API key
OPENAI_DEFAULT_MODEL=gpt-4-turbo-preview  # Model to use
DATABASE_URL=postgresql+asyncpg://...     # Database connection
```

### Key Files
- `app/services/agent_service.py` - Agent orchestration logic
- `app/prompts/system_prompt.txt` - Agent personality and guidelines
- `app/mcp_tools/registry.py` - Tool schemas and descriptions
- `app/mcp_tools/task_tools.py` - Tool implementations

### API Endpoint
```
POST /api/{user_id}/chat
Authorization: Bearer <jwt-token>
Content-Type: application/json

{
  "message": "natural language message",
  "conversation_id": "optional-uuid"
}
```

---

## Success!

If you've completed all steps and the checklist, your Agent Reasoning Layer is ready to use! 🎉

Users can now manage their tasks through natural conversation instead of clicking buttons.
