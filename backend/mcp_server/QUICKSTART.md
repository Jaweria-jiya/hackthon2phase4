# MCP Server Quickstart Guide

This guide will help you set up and test the MCP (Model Context Protocol) server for task management.

---

## Prerequisites

- Python 3.11+
- PostgreSQL database running
- Backend dependencies installed
- Test user created in database

---

## Step 1: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `mcp>=1.16.0` - MCP SDK
- `sqlmodel` - ORM for database
- `asyncpg` - Async PostgreSQL driver
- Other backend dependencies

---

## Step 2: Configure Environment

Ensure your `.env` file has the correct database connection:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

---

## Step 3: Create Test User

The MCP server requires a valid user_id for all operations. Create a test user:

```bash
# Using psql
psql -d your_database -c "INSERT INTO users (id, email, password_hash) VALUES ('550e8400-e29b-41d4-a716-446655440000', 'test@example.com', 'hash');"
```

Or use the existing user creation endpoint from Phase II.

**Test User ID**: `550e8400-e29b-41d4-a716-446655440000`

---

## Step 4: Run the MCP Server

Start the server in stdio mode:

```bash
cd backend
python -m mcp_server.server
```

The server will:
- Initialize the MCP protocol
- Register 5 task management tools
- Listen for tool calls via stdio

**Note**: The server runs in stdio mode and communicates via standard input/output. It's designed to be used by MCP clients like Claude Desktop, not directly from the command line.

---

## Step 5: Test with Python Script

Since the server uses stdio transport, test it programmatically:

```python
import asyncio
from mcp_server.tools.task_tools import add_task, list_tasks

async def test():
    # Create a task
    result = await add_task(
        user_id="550e8400-e29b-41d4-a716-446655440000",
        title="Test Task",
        description="This is a test"
    )
    print(f"Created: {result}")

    # List tasks
    result = await list_tasks(
        user_id="550e8400-e29b-41d4-a716-446655440000"
    )
    print(f"Tasks: {result}")

asyncio.run(test())
```

---

## Step 6: Run Validation Tests

### Test 1: Stateless Execution

Verify that the server executes tools without shared state:

```bash
cd backend
python -m tests.mcp.test_stateless
```

**Expected Output**:
```
======================================================================
STATELESS EXECUTION TEST
======================================================================

Test User ID: <uuid>

1. Testing multiple add_task calls...
   ✓ Task 1 created: <id>
   ✓ Task 2 created: <id>
   ...

✓ STATELESS EXECUTION TEST PASSED
======================================================================
```

### Test 2: User Isolation

Verify that users can only access their own data:

```bash
cd backend
python -m tests.mcp.test_user_isolation
```

**Expected Output**:
```
======================================================================
USER ISOLATION TEST
======================================================================

User A ID: <uuid>
User B ID: <uuid>

1. Creating tasks for User A...
   ✓ Created 2 tasks for User A
...

✓ USER ISOLATION TEST PASSED
======================================================================
```

---

## Step 7: Configure Claude Desktop (Optional)

To use the MCP server with Claude Desktop:

1. Locate your Claude Desktop config file:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

2. Add the MCP server configuration:

```json
{
  "mcpServers": {
    "task-management": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "/absolute/path/to/backend",
      "env": {
        "PYTHONPATH": "/absolute/path/to/backend",
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/dbname"
      }
    }
  }
}
```

3. Restart Claude Desktop

4. The task management tools should now be available in Claude Desktop

---

## Available Tools

### 1. add_task

Create a new task.

**Parameters**:
- `user_id` (required): User UUID
- `title` (required): Task title
- `description` (optional): Task description
- `scheduled_date` (optional): Date in YYYY-MM-DD format

**Example**:
```python
await add_task(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    title="Buy groceries",
    description="Milk, eggs, bread",
    scheduled_date="2026-02-15"
)
```

### 2. list_tasks

List all tasks for a user.

**Parameters**:
- `user_id` (required): User UUID
- `completed` (optional): Filter by completion status (true/false)

**Example**:
```python
await list_tasks(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    completed=False
)
```

### 3. update_task

Update an existing task.

**Parameters**:
- `user_id` (required): User UUID
- `task_id` (required): Task UUID
- `title` (optional): New title
- `description` (optional): New description
- `scheduled_date` (optional): New date in YYYY-MM-DD format

**Example**:
```python
await update_task(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    task_id="<task-uuid>",
    title="Buy groceries and snacks"
)
```

### 4. delete_task

Delete a task permanently.

**Parameters**:
- `user_id` (required): User UUID
- `task_id` (required): Task UUID

**Example**:
```python
await delete_task(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    task_id="<task-uuid>"
)
```

### 5. complete_task

Toggle task completion status.

**Parameters**:
- `user_id` (required): User UUID
- `task_id` (required): Task UUID

**Example**:
```python
await complete_task(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    task_id="<task-uuid>"
)
```

---

## Troubleshooting

### Issue: "Invalid user_id format"

**Cause**: user_id is not a valid UUID

**Solution**: Ensure user_id is a valid UUID string:
```python
from uuid import uuid4
user_id = str(uuid4())
```

### Issue: "Task not found"

**Cause**: Task doesn't exist or belongs to different user

**Solution**:
- Verify task_id is correct
- Ensure user_id matches the task owner
- Check database for task existence

### Issue: "Failed to create task: foreign key violation"

**Cause**: user_id doesn't exist in users table

**Solution**: Create the user first or use an existing user_id

### Issue: "Database connection failed"

**Cause**: PostgreSQL not running or wrong connection string

**Solution**:
- Verify PostgreSQL is running: `pg_isready`
- Check DATABASE_URL in .env
- Test connection: `psql $DATABASE_URL`

### Issue: "Module not found: mcp"

**Cause**: MCP SDK not installed

**Solution**:
```bash
pip install mcp>=1.16.0
```

---

## Performance Expectations

- **Tool execution**: < 500ms per call
- **Database query**: < 200ms
- **Concurrent calls**: 20+ simultaneous
- **Session cleanup**: Automatic via context managers

---

## Security Notes

1. **User Isolation**: All queries filter by user_id - no cross-user access possible
2. **UUID Validation**: All IDs validated before database queries
3. **SQL Injection**: Protected by SQLModel ORM (parameterized queries)
4. **Stateless**: No shared state between calls - each call creates new session

---

## Next Steps

1. ✅ Server running and tools working
2. ✅ Validation tests passing
3. ✅ Claude Desktop configured (optional)
4. 📝 Monitor logs for errors
5. 📝 Test with real users
6. 📝 Gather feedback for improvements

---

## Support

For issues or questions:
- Check logs in `backend.log`
- Review README.md for detailed documentation
- Check database connection and user existence
- Verify all dependencies installed

---

**Status**: MCP Server Ready ✅
