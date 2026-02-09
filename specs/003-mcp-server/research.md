# Research & Architecture Decisions - MCP Server

## Overview

This document captures the research findings and architecture decisions made for the standalone MCP server implementation.

---

## Decision 1: MCP Protocol Implementation

**Decision**: Use the official MCP SDK (`mcp` package) with stdio transport

**Rationale**:
- Official SDK ensures protocol compliance
- Stdio transport is standard for MCP servers
- Well-documented and maintained by Anthropic
- Compatible with Claude Desktop and other MCP clients

**Alternatives Considered**:
1. **Custom MCP implementation**: Rejected - reinventing the wheel, maintenance burden
2. **HTTP transport**: Rejected - stdio is the standard, simpler for local tools
3. **WebSocket transport**: Rejected - unnecessary complexity for local tools

**Implementation Details**:
- Server uses `mcp.server.Server` class
- Transport via `mcp.server.stdio.stdio_server()`
- Tool schemas defined using `mcp.types.Tool`
- Responses formatted as `mcp.types.TextContent`

---

## Decision 2: Directory Structure & Naming

**Decision**: Use `mcp_server/` directory name to avoid naming conflicts

**Rationale**:
- Original `mcp/` directory conflicted with installed `mcp` package
- Python import system prioritizes local directories
- Caused circular import errors
- `mcp_server/` clearly indicates it's our server implementation

**Alternatives Considered**:
1. **Keep `mcp/` name**: Rejected - circular import issues
2. **Use `tools/` name**: Rejected - too generic, unclear purpose
3. **Use `mcp_tools/` name**: Rejected - still potential for confusion

**Implementation Details**:
```
backend/
├── mcp_server/
│   ├── __init__.py
│   ├── server.py
│   ├── tools/
│   │   ├── __init__.py
│   │   └── task_tools.py
│   ├── mcp-config.json
│   └── README.md
```

---

## Decision 3: Tool Input Schema Design

**Decision**: Use flat parameter structure with user_id as required parameter

**Rationale**:
- Simple and intuitive for AI agents
- user_id explicitly required for security
- Matches REST API parameter patterns
- Easy to validate and document

**Schema Pattern**:
```json
{
  "type": "object",
  "properties": {
    "user_id": {"type": "string", "description": "User ID (UUID format)"},
    "title": {"type": "string", "description": "Task title"},
    "description": {"type": "string", "description": "Optional description"}
  },
  "required": ["user_id", "title"]
}
```

**Alternatives Considered**:
1. **Nested objects**: Rejected - unnecessary complexity
2. **Authentication token**: Rejected - MCP tools are local, user_id sufficient
3. **Session-based user**: Rejected - violates stateless requirement

---

## Decision 4: Output Normalization Format

**Decision**: Structured JSON with success flag + human-readable text formatting

**Rationale**:
- Consistent error handling across all tools
- Easy for AI to parse success/failure
- Human-readable output for Claude Desktop
- Supports both programmatic and conversational use

**Output Format**:
```python
# Success
{
    "success": True,
    "task": {...},
    "message": "Task created successfully"
}

# Error
{
    "success": False,
    "error": "Task not found: {task_id}"
}
```

**Human-Readable Formatting**:
- Use symbols: ✓ (completed), ○ (incomplete)
- Structured lists with indentation
- Clear section headers
- Concise messages

**Alternatives Considered**:
1. **Exception-based errors**: Rejected - harder for AI to handle
2. **HTTP status codes**: Rejected - not applicable to MCP protocol
3. **Plain text only**: Rejected - harder to parse programmatically

---

## Decision 5: Database Session Management

**Decision**: Create new AsyncSession for each tool call using context manager

**Rationale**:
- Ensures stateless execution
- Automatic cleanup on success/failure
- Connection pooling handled by SQLAlchemy
- No session leaks

**Implementation Pattern**:
```python
async def add_task(user_id: str, title: str):
    async with AsyncSession(engine) as session:
        # Perform operation
        task = Task(...)
        session.add(task)
        await session.commit()
        await session.refresh(task)
        return {"success": True, "task": {...}}
```

**Alternatives Considered**:
1. **Shared session pool**: Rejected - violates stateless requirement
2. **Manual session management**: Rejected - error-prone, leak risk
3. **Dependency injection**: Rejected - unnecessary for MCP tools

---

## Decision 6: Error Mapping Strategy

**Decision**: Catch all exceptions, wrap in structured response, log details

**Rationale**:
- Prevents server crashes
- Provides clear error messages to users
- Maintains security (no stack traces to clients)
- Enables debugging via logs

**Error Handling Pattern**:
```python
try:
    # Tool logic
    return {"success": True, ...}
except ValueError as e:
    return {"success": False, "error": f"Invalid input: {str(e)}"}
except Exception as e:
    logger.error(f"Tool failed: {str(e)}", exc_info=True)
    return {"success": False, "error": f"Operation failed: {str(e)}"}
```

**Error Categories**:
1. **Validation errors**: Invalid UUID, missing required fields
2. **Not found errors**: Task/user doesn't exist
3. **Database errors**: Connection issues, constraint violations
4. **Unexpected errors**: Catch-all for unknown issues

---

## Decision 7: Reuse Phase II Models

**Decision**: Import and use existing SQLModel models directly, no duplication

**Rationale**:
- Single source of truth for data models
- Automatic schema consistency
- Reduces maintenance burden
- Leverages existing validation rules

**Implementation**:
```python
from app.models.task import Task
from app.database import engine

# Use existing models directly
task = Task(user_id=user_uuid, title=title, ...)
```

**Alternatives Considered**:
1. **Duplicate models**: Rejected - maintenance nightmare, drift risk
2. **DTO layer**: Rejected - unnecessary abstraction for MCP tools
3. **Separate database**: Rejected - data inconsistency risk

---

## Decision 8: Tool Registration Pattern

**Decision**: Declarative tool registration with JSON schemas in server.py

**Rationale**:
- Clear tool discovery
- Self-documenting via schemas
- Easy to add new tools
- MCP protocol compliance

**Registration Pattern**:
```python
@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="add_task",
            description="Create a new task...",
            inputSchema={...}
        ),
        # More tools...
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "add_task":
        return await add_task(**arguments)
    # More routing...
```

**Alternatives Considered**:
1. **Decorator-based registration**: Rejected - less explicit, harder to debug
2. **Dynamic discovery**: Rejected - too magical, harder to maintain
3. **Separate registry file**: Rejected - splits related code

---

## Decision 9: Testing Strategy

**Decision**: Direct function testing with real database, no mocking

**Rationale**:
- Tests actual database interactions
- Catches integration issues
- Validates foreign key constraints
- Ensures user isolation works

**Test Pattern**:
```python
async def test_all_tools():
    user_id = 'valid-uuid'

    # Test create
    result = await add_task(user_id, 'Test Task')
    assert result['success']

    # Test list
    result = await list_tasks(user_id)
    assert len(result['tasks']) > 0

    # Test complete, update, delete...
```

**Alternatives Considered**:
1. **Mock database**: Rejected - doesn't test real behavior
2. **Separate test database**: Considered - could be added for CI/CD
3. **Unit tests only**: Rejected - integration issues missed

---

## Decision 10: Client Configuration

**Decision**: Provide JSON config template for Claude Desktop integration

**Rationale**:
- Standard MCP client configuration format
- Easy copy-paste setup
- Documents required environment variables
- Works with any MCP client

**Configuration Format**:
```json
{
  "mcpServers": {
    "task-management": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "/path/to/backend",
      "env": {"PYTHONPATH": "/path/to/backend"}
    }
  }
}
```

---

## Technology Stack

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| MCP SDK | `mcp` | 1.16.0 | Official SDK, protocol compliance |
| Database | PostgreSQL | 14+ | Existing Phase II database |
| ORM | SQLModel | Latest | Existing Phase II ORM |
| Python | Python | 3.11+ | Async/await support, type hints |
| Transport | stdio | - | MCP standard for local tools |

---

## Performance Considerations

**Database Connection Pooling**:
- SQLAlchemy handles connection pooling automatically
- Default pool size: 5 connections
- Max overflow: 15 connections
- Pool recycle: 3600 seconds

**Query Optimization**:
- All queries use indexes (user_id, task_id)
- Limit results where appropriate
- No N+1 query issues

**Expected Performance**:
- Tool execution: < 500ms
- Database queries: < 200ms
- Concurrent calls: 20+ simultaneous

---

## Security Considerations

**User Isolation**:
- All queries filter by user_id
- UUID validation prevents injection
- Foreign key constraints enforce referential integrity

**Error Messages**:
- No stack traces to clients
- No sensitive data in errors
- Generic messages for security issues

**Input Validation**:
- UUID format validation
- String length limits
- Date format validation
- SQL injection protection via ORM

---

## Deployment Considerations

**Running the Server**:
```bash
cd backend
python -m mcp_server.server
```

**Environment Variables**:
- `DATABASE_URL`: PostgreSQL connection string
- `PYTHONPATH`: Backend directory path

**Monitoring**:
- Structured logging to stdout
- Database query performance logs
- Error tracking with stack traces

---

## Future Enhancements

**Potential Improvements**:
1. Add authentication layer (JWT validation)
2. Implement tool versioning
3. Add rate limiting per user
4. Support HTTP transport for remote clients
5. Add caching layer for read operations
6. Implement batch operations
7. Add webhook notifications

**Not Planned**:
- GraphQL support (REST API sufficient)
- Real-time updates (polling sufficient)
- Multi-tenancy (single database sufficient)

---

## Lessons Learned

1. **Naming matters**: Avoid conflicts with installed packages
2. **Stateless is simple**: No session management complexity
3. **Reuse is powerful**: Phase II models saved significant time
4. **Testing is essential**: Real database tests caught foreign key issues
5. **Documentation is critical**: README enables self-service setup

---

## References

- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [MCP SDK Documentation](https://github.com/anthropics/mcp)
- [SQLModel Documentation](https://sqlmodel.tiangolo.com/)
- [FastAPI Best Practices](https://fastapi.tiangolo.com/tutorial/)
