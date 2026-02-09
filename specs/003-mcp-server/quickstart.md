# Quickstart Guide - MCP Server

## Overview

This guide will help you set up and test the standalone MCP server for task management in under 10 minutes.

---

## Prerequisites

Before starting, ensure you have:

- ✅ Python 3.11 or higher installed
- ✅ PostgreSQL database running (Neon or local)
- ✅ Phase II task management API deployed
- ✅ Git repository cloned

---

## Step 1: Install Dependencies

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Verify MCP SDK is installed
pip show mcp
```

**Expected Output**:
```
Name: mcp
Version: 1.16.0
Summary: Model Context Protocol SDK
```

---

## Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your database credentials
nano .env
```

**Required Variables**:
```env
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/database
PYTHONPATH=/path/to/backend
```

---

## Step 3: Run Database Migrations

```bash
# Ensure database schema is up to date
alembic upgrade head
```

**Expected Output**:
```
INFO  [alembic.runtime.migration] Running upgrade -> 001_create_tasks_table
INFO  [alembic.runtime.migration] Running upgrade 001 -> 002_add_conversations_messages
```

---

## Step 4: Create Test User

The MCP tools require a valid user_id. Create a test user:

```bash
python << 'EOF'
import asyncio
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import engine
from app.models.user import User
from uuid import UUID

async def create_test_user():
    user_id = UUID('550e8400-e29b-41d4-a716-446655440000')

    async with AsyncSession(engine) as session:
        result = await session.exec(select(User).where(User.id == user_id))
        existing_user = result.first()

        if existing_user:
            print(f'User already exists: {existing_user.email}')
            return user_id

        user = User(
            id=user_id,
            email='test@example.com',
            password_hash='$2b$12$test_hash_for_mcp_testing'
        )
        session.add(user)
        await session.commit()
        print(f'Created test user: {user.email}')
        print(f'User ID: {user_id}')
        return user_id

asyncio.run(create_test_user())
EOF
```

**Save the User ID**: `550e8400-e29b-41d4-a716-446655440000`

---

## Step 5: Test MCP Tools Directly

Test the tools before setting up the MCP server:

```bash
python << 'EOF'
import asyncio
from mcp_server.tools.task_tools import add_task, list_tasks, complete_task

async def test():
    user_id = '550e8400-e29b-41d4-a716-446655440000'

    # Create a task
    print('Creating task...')
    result = await add_task(user_id, 'Test Task', 'Testing MCP')
    print(f"Success: {result['success']}")

    if result['success']:
        task_id = result['task']['id']
        print(f"Task ID: {task_id}")

        # List tasks
        print('\nListing tasks...')
        result = await list_tasks(user_id)
        print(f"Found {result['count']} task(s)")

        # Complete task
        print('\nCompleting task...')
        result = await complete_task(user_id, task_id)
        print(f"Success: {result['success']}")

asyncio.run(test())
EOF
```

**Expected Output**:
```
Creating task...
Success: True
Task ID: 5e7a495c-3f99-44e0-a026-c86bed98c099

Listing tasks...
Found 1 task(s)

Completing task...
Success: True
```

---

## Step 6: Run MCP Server

Start the MCP server in standalone mode:

```bash
cd backend
python -m mcp_server.server
```

**Expected Behavior**:
- Server starts and listens on stdio
- No output until client connects
- Press Ctrl+C to stop

---

## Step 7: Configure Claude Desktop

### Windows

1. **Locate config file**:
   ```
   %APPDATA%\Claude\claude_desktop_config.json
   ```

2. **Edit configuration**:
   ```json
   {
     "mcpServers": {
       "task-management": {
         "command": "python",
         "args": ["-m", "mcp_server.server"],
         "cwd": "C:\\Users\\YourName\\path\\to\\backend",
         "env": {
           "PYTHONPATH": "C:\\Users\\YourName\\path\\to\\backend"
         }
       }
     }
   }
   ```

3. **Update paths**: Replace `C:\\Users\\YourName\\path\\to\\backend` with your actual path

### macOS

1. **Locate config file**:
   ```
   ~/Library/Application Support/Claude/claude_desktop_config.json
   ```

2. **Edit configuration**:
   ```json
   {
     "mcpServers": {
       "task-management": {
         "command": "python3",
         "args": ["-m", "mcp_server.server"],
         "cwd": "/Users/yourname/path/to/backend",
         "env": {
           "PYTHONPATH": "/Users/yourname/path/to/backend"
         }
       }
     }
   }
   ```

3. **Update paths**: Replace `/Users/yourname/path/to/backend` with your actual path

### Linux

1. **Locate config file**:
   ```
   ~/.config/Claude/claude_desktop_config.json
   ```

2. **Edit configuration**: Same as macOS

---

## Step 8: Test with Claude Desktop

1. **Restart Claude Desktop** completely (quit and reopen)

2. **Verify connection**:
   - Look for MCP server indicator in Claude Desktop
   - Should show "task-management" server connected

3. **Test commands**:

   ```
   List my tasks for user 550e8400-e29b-41d4-a716-446655440000
   ```

   ```
   Create a task called "Review MCP implementation" for user 550e8400-e29b-41d4-a716-446655440000
   ```

   ```
   Show me all completed tasks for user 550e8400-e29b-41d4-a716-446655440000
   ```

**Expected Behavior**:
- Claude should use the MCP tools automatically
- Responses should show task details
- Database should be updated

---

## Step 9: Verify Database Changes

Check that tasks were created in the database:

```bash
python << 'EOF'
import asyncio
from mcp_server.tools.task_tools import list_tasks

async def verify():
    user_id = '550e8400-e29b-41d4-a716-446655440000'
    result = await list_tasks(user_id)

    print(f"Total tasks: {result['count']}")
    for task in result['tasks']:
        status = 'DONE' if task['completed'] else 'TODO'
        print(f"  [{status}] {task['title']}")

asyncio.run(verify())
EOF
```

---

## Troubleshooting

### Issue: "Module not found: mcp_server"

**Solution**:
```bash
# Ensure PYTHONPATH is set
export PYTHONPATH=/path/to/backend

# Or run from backend directory
cd backend
python -m mcp_server.server
```

### Issue: "Foreign key violation on user_id"

**Solution**: Create the test user (see Step 4)

### Issue: "Cannot connect to database"

**Solution**:
```bash
# Check DATABASE_URL in .env
cat .env | grep DATABASE_URL

# Test database connection
python -c "from app.database import engine; print('Connected')"
```

### Issue: "Claude Desktop not showing MCP server"

**Solution**:
1. Check config file path is correct
2. Verify JSON syntax (use JSONLint)
3. Ensure paths use correct slashes (Windows: `\\`, Unix: `/`)
4. Restart Claude Desktop completely
5. Check Claude Desktop logs for errors

### Issue: "Tools execute but database not updated"

**Solution**:
```bash
# Check database migrations
alembic current

# Run migrations if needed
alembic upgrade head
```

---

## Testing Checklist

Use this checklist to verify everything works:

- [ ] MCP SDK installed (`pip show mcp`)
- [ ] Database migrations applied (`alembic current`)
- [ ] Test user created (user_id: `550e8400...`)
- [ ] Direct tool test passes (Step 5)
- [ ] MCP server starts without errors (Step 6)
- [ ] Claude Desktop config updated (Step 7)
- [ ] Claude Desktop shows server connected (Step 8)
- [ ] Can create task via Claude Desktop
- [ ] Can list tasks via Claude Desktop
- [ ] Can complete task via Claude Desktop
- [ ] Database shows updated tasks (Step 9)

---

## Next Steps

Once the quickstart is complete:

1. **Create real users**: Use the signup API endpoint
2. **Test with real user IDs**: Replace test UUID with actual user IDs
3. **Monitor performance**: Check logs for slow queries
4. **Add more tools**: Extend with additional functionality
5. **Deploy to production**: Set up proper environment variables

---

## Quick Reference

### User ID for Testing
```
550e8400-e29b-41d4-a716-446655440000
```

### Start MCP Server
```bash
cd backend
python -m mcp_server.server
```

### Test Tool Directly
```bash
python -c "
import asyncio
from mcp_server.tools.task_tools import list_tasks
print(asyncio.run(list_tasks('550e8400-e29b-41d4-a716-446655440000')))
"
```

### Claude Desktop Config Location
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

---

## Support

For issues or questions:

1. Check the troubleshooting section above
2. Review the full README at `backend/mcp_server/README.md`
3. Check server logs for error messages
4. Verify database connection and migrations

---

## Success!

If you've completed all steps and the checklist, your MCP server is ready to use! 🎉

You can now:
- ✅ Manage tasks via Claude Desktop
- ✅ Use natural language to interact with your task database
- ✅ Extend with additional tools as needed
