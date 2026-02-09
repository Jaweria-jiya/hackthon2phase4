# MCP Server - Task Management Tools

## Overview

This is a standalone MCP (Model Context Protocol) server that exposes task management functionality. It can be used by any MCP-compatible client such as Claude Desktop, IDEs, or custom applications.

## Features

- **Stateless Tools**: Each tool validates user identity and persists data via SQLModel
- **5 Task Operations**:
  - `add_task` - Create a new task
  - `list_tasks` - List all tasks (with optional filtering)
  - `update_task` - Update task details
  - `delete_task` - Delete a task
  - `complete_task` - Toggle task completion status
- **Human-Readable Output**: Results formatted for easy reading
- **Error Handling**: Comprehensive error messages for all failure scenarios

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL database (Neon or local)
- MCP SDK installed: `pip install mcp`

### Setup

1. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

3. **Run database migrations**:
   ```bash
   alembic upgrade head
   ```

## Usage

### Running the Server

**Standalone mode** (for testing):
```bash
cd backend
python -m mcp.server
```

The server will start and listen on stdio for MCP protocol messages.

### Connecting from Claude Desktop

1. **Locate your Claude Desktop config**:
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`

2. **Add the server configuration**:
   ```json
   {
     "mcpServers": {
       "task-management": {
         "command": "python",
         "args": ["-m", "mcp.server"],
         "cwd": "C:\\Users\\ALI\\Desktop\\hack2phase3\\backend",
         "env": {
           "PYTHONPATH": "C:\\Users\\ALI\\Desktop\\hack2phase3\\backend"
         }
       }
     }
   }
   ```

3. **Restart Claude Desktop**

4. **Verify connection**:
   - Open Claude Desktop
   - Look for the MCP server indicator
   - Try: "List my tasks" or "Create a task called 'Test'"

### Connecting from Other MCP Clients

Any MCP-compatible client can connect using the stdio transport:

```python
from mcp.client import ClientSession
from mcp.client.stdio import stdio_client

async with stdio_client(
    command="python",
    args=["-m", "mcp.server"],
    cwd="/path/to/backend"
) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize
        await session.initialize()

        # List available tools
        tools = await session.list_tools()

        # Call a tool
        result = await session.call_tool(
            "list_tasks",
            {"user_id": "your-user-uuid"}
        )
```

## Available Tools

### add_task

Create a new task for the user.

**Parameters**:
- `user_id` (required): User ID in UUID format
- `title` (required): Task title
- `description` (optional): Task description
- `scheduled_date` (optional): Scheduled date in YYYY-MM-DD format

**Example**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "scheduled_date": "2026-02-10"
}
```

**Response**:
```
○ Buy groceries
Description: Milk, eggs, bread
Scheduled: 2026-02-10
ID: 660e8400-e29b-41d4-a716-446655440001
```

### list_tasks

List all tasks for the user.

**Parameters**:
- `user_id` (required): User ID in UUID format
- `completed` (optional): Filter by completion status (true/false)

**Example**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "completed": false
}
```

**Response**:
```
Found 2 task(s):

○ Buy groceries
  Description: Milk, eggs, bread
  Scheduled: 2026-02-10
  ID: 660e8400-e29b-41d4-a716-446655440001

○ Finish project
  Description: Complete Phase 3
  ID: 770e8400-e29b-41d4-a716-446655440002
```

### update_task

Update an existing task.

**Parameters**:
- `user_id` (required): User ID in UUID format
- `task_id` (required): Task ID in UUID format
- `title` (optional): New task title
- `description` (optional): New task description
- `scheduled_date` (optional): New scheduled date in YYYY-MM-DD format

**Example**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_id": "660e8400-e29b-41d4-a716-446655440001",
  "title": "Buy groceries and cook dinner"
}
```

### delete_task

Delete a task permanently.

**Parameters**:
- `user_id` (required): User ID in UUID format
- `task_id` (required): Task ID in UUID format

**Example**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_id": "660e8400-e29b-41d4-a716-446655440001"
}
```

**Response**:
```
Task 'Buy groceries' deleted successfully
```

### complete_task

Toggle the completion status of a task.

**Parameters**:
- `user_id` (required): User ID in UUID format
- `task_id` (required): Task ID in UUID format

**Example**:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_id": "660e8400-e29b-41d4-a716-446655440001"
}
```

**Response**:
```
✓ Buy groceries
ID: 660e8400-e29b-41d4-a716-446655440001

Task marked as completed
```

## Architecture

### Stateless Design

Each tool call:
1. Receives user_id as a parameter
2. Validates the user_id format
3. Creates a new database session
4. Performs the operation with user isolation
5. Commits and closes the session
6. Returns a formatted result

This ensures:
- No shared state between calls
- Automatic connection pooling
- User data isolation
- Clean error handling

### Security

- **User Isolation**: All queries filter by user_id
- **UUID Validation**: All IDs validated before database queries
- **SQL Injection Protection**: SQLModel ORM prevents SQL injection
- **Error Messages**: No sensitive data leaked in error messages

## Troubleshooting

### Server won't start

**Check Python path**:
```bash
python -c "import sys; print(sys.path)"
```

**Check MCP SDK**:
```bash
pip show mcp
```

**Check database connection**:
```bash
python -c "from app.database import engine; print('Database connected')"
```

### Tools not appearing in Claude Desktop

1. Check the config file path is correct
2. Verify the `cwd` path in the config
3. Restart Claude Desktop completely
4. Check Claude Desktop logs for errors

### Tool execution errors

**Check user_id format**:
- Must be a valid UUID string
- Example: `550e8400-e29b-41d4-a716-446655440000`

**Check database migrations**:
```bash
alembic current
alembic upgrade head
```

## Development

### Testing the Server

```bash
# Run the server in test mode
cd backend
python -m mcp.server

# In another terminal, send test messages
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python -m mcp.server
```

### Adding New Tools

1. Add the tool function to `mcp/tools/task_tools.py`
2. Register the tool in `mcp/server.py` in `list_tools()`
3. Add the tool routing in `call_tool()`
4. Update this README with the new tool documentation

## License

Part of the Todo Full-Stack Web Application project.
