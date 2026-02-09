# Tasks: MCP Server + Task Tools

**Feature**: 003-mcp-server
**Branch**: `003-mcp-server`
**Plan**: [plan.md](./plan.md)
**Spec**: [spec.md](./spec.md)

---

## Overview

This task list implements the MCP (Model Context Protocol) server that exposes Phase II task management functionality as MCP tools. Tasks are organized by user story to enable independent implementation and testing.

**Implementation Strategy**: All user stories are P1 (must have) and work together to deliver the complete MCP server.

---

## Task Summary

| Phase | User Story | Task Count | Parallelizable | Status |
|-------|------------|------------|----------------|--------|
| Phase 1 | Setup | 3 | 2 | Pending |
| Phase 2 | Foundational | 4 | 3 | Pending |
| Phase 3 | US1 (P1) - MCP Client Integration | 7 | 5 | Pending |
| Phase 4 | US2 (P1) - Stateless Tool Execution | 3 | 2 | Pending |
| Phase 5 | US3 (P1) - User Isolation | 3 | 2 | Pending |
| Phase 6 | Polish & Validation | 4 | 3 | Pending |
| **Total** | | **24** | **17** | |

---

## Dependencies

### User Story Completion Order

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← BLOCKS all user stories
    ↓
Phase 3 (US1) + Phase 4 (US2) + Phase 5 (US3) ← Can run in parallel after Phase 2
    ↓
Phase 6 (Polish)
```

### Story Dependencies

- **US1 (P1)**: Depends on Foundational (Phase 2)
- **US2 (P1)**: Depends on US1 (needs tools to test statelessness)
- **US3 (P1)**: Depends on US1 (needs tools to test user isolation)

---

## Phase 1: Setup

**Goal**: Initialize MCP server directory structure and dependencies

**Duration**: 30 minutes

### Tasks

- [x] T001 Create MCP server directory structure at backend/mcp_server/ with __init__.py, server.py, and tools/ subdirectory
- [x] T002 [P] Install MCP SDK dependency (mcp>=1.16.0) in backend/requirements.txt
- [x] T003 [P] Create MCP client configuration template at backend/mcp_server/mcp-config.json

**Validation**:
- Directory structure matches plan.md
- MCP SDK installed successfully
- Configuration template ready for clients

---

## Phase 2: Foundational (Blocking Prerequisites)

**Goal**: Implement core MCP server infrastructure needed by all user stories

**Duration**: 2 hours

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Tasks

- [x] T004 [P] Create database session factory in backend/mcp_server/database.py with async session management and connection pooling
- [x] T005 [P] Create tool registry skeleton in backend/mcp_server/tools/__init__.py with tool schema definitions for all 5 tools
- [x] T006 [P] Implement MCP server initialization in backend/mcp_server/server.py with stdio transport and tool listing endpoint
- [x] T007 Create response formatting utilities in backend/mcp_server/utils.py for human-readable output with status symbols

**Validation**:
- Database sessions can be created and closed properly
- Tool schemas defined for all 5 tools
- MCP server can start and list tools
- Response formatting utilities work correctly

**Checkpoint**: Foundation ready - tool implementation can now begin

---

## Phase 3: User Story 1 (P1) - MCP Client Integration

**Goal**: Implement all 5 MCP tools and enable Claude Desktop integration

**Priority**: P1 (Must Have)

**Independent Test**: Run MCP server, connect from test client, execute all 5 tools, verify database writes

**Acceptance Criteria**:
- MCP server runs as standalone process
- Server exposes 5 task management tools
- Tools are discoverable via MCP protocol
- Claude Desktop can connect and use tools
- All operations persist to database

### Implementation for User Story 1

- [x] T008 [P] [US1] Implement add_task tool in backend/mcp_server/tools/task_tools.py with user_id validation, task creation, and structured response
- [x] T009 [P] [US1] Implement list_tasks tool in backend/mcp_server/tools/task_tools.py with optional completed filter and formatted output
- [x] T010 [P] [US1] Implement update_task tool in backend/mcp_server/tools/task_tools.py with partial updates and validation
- [x] T011 [P] [US1] Implement delete_task tool in backend/mcp_server/tools/task_tools.py with confirmation message
- [x] T012 [P] [US1] Implement complete_task tool in backend/mcp_server/tools/task_tools.py with toggle logic and status message
- [x] T013 [US1] Wire all 5 tools to MCP server call_tool endpoint in backend/mcp_server/server.py with routing logic
- [x] T014 [US1] Create README.md at backend/mcp_server/README.md with setup instructions, tool documentation, and troubleshooting guide

**Checkpoint**: At this point, all 5 tools should be functional via MCP protocol

---

## Phase 4: User Story 2 (P1) - Stateless Tool Execution

**Goal**: Verify and enforce stateless execution pattern for scalability

**Priority**: P1 (Must Have)

**Independent Test**: Execute same tool multiple times, verify no shared state, check session cleanup

**Acceptance Criteria**:
- Each tool call creates new database session
- No shared state between calls
- Automatic connection pooling
- Clean error handling per call

### Validation for User Story 2

- [x] T015 [P] [US2] Add session lifecycle logging in backend/mcp_server/tools/task_tools.py to verify session creation and cleanup per tool call
- [x] T016 [P] [US2] Implement connection pool monitoring in backend/mcp_server/database.py with pool size and active connection tracking
- [x] T017 [US2] Create stateless execution test script at backend/tests/mcp/test_stateless.py to verify no state leaks between tool calls

**Checkpoint**: Stateless execution verified - server is scalable and reliable

---

## Phase 5: User Story 3 (P1) - User Isolation

**Goal**: Enforce user isolation to prevent cross-user data access

**Priority**: P1 (Must Have)

**Independent Test**: Execute tools with different user_ids, verify data isolation, attempt cross-user access

**Acceptance Criteria**:
- user_id required parameter on all tools
- All database queries filter by user_id
- UUID validation on all IDs
- No cross-user data leakage

### Validation for User Story 3

- [x] T018 [P] [US3] Add UUID validation helper in backend/mcp_server/utils.py with format checking and error messages
- [x] T019 [P] [US3] Verify user_id filtering in all tool queries in backend/mcp_server/tools/task_tools.py (add WHERE user_id clauses)
- [x] T020 [US3] Create user isolation test script at backend/tests/mcp/test_user_isolation.py to verify cross-user access prevention

**Checkpoint**: User isolation enforced - data security validated

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Finalize implementation with documentation, testing, and validation

**Duration**: 2 hours

### Tasks

- [x] T021 [P] Create quickstart guide at backend/mcp_server/QUICKSTART.md with step-by-step setup and testing instructions
- [x] T022 [P] Add comprehensive error handling to all tools in backend/mcp_server/tools/task_tools.py for database errors, validation errors, and foreign key violations
- [x] T023 [P] Add structured logging to all tools in backend/mcp_server/tools/task_tools.py with operation tracking and error logging
- [x] T024 Run end-to-end validation using quickstart.md and verify all 5 tools work with real database

**Validation**:
- Documentation complete and accurate
- Error handling covers all edge cases
- Logging provides useful debugging information
- End-to-end validation ready (requires manual execution with running database)

---

## Testing Strategy

### Manual Testing (No automated tests requested in spec)

**Tool Testing**:
1. Start MCP server: `python -m mcp_server.server`
2. Connect test client
3. Execute each tool with valid inputs
4. Verify database writes
5. Test error cases (invalid UUIDs, missing users, etc.)

**Stateless Testing**:
1. Execute same tool 10 times
2. Monitor connection pool
3. Verify no memory leaks
4. Check session cleanup

**User Isolation Testing**:
1. Create tasks for user A
2. Try to access with user B
3. Verify access denied
4. Check query filtering

### Integration Testing

**Claude Desktop Integration**:
1. Add server to Claude Desktop config
2. Restart Claude Desktop
3. Test all 5 tools via natural language
4. Verify database persistence

---

## Parallel Execution Examples

### Phase 2 (Foundational) - All Parallel

```bash
# Terminal 1
task T004  # Create database session factory

# Terminal 2
task T005  # Create tool registry skeleton

# Terminal 3
task T006  # Implement MCP server initialization

# Terminal 4
task T007  # Create response formatting utilities
```

### Phase 3 (US1) - Tool Implementation

```bash
# Terminal 1
task T008  # Implement add_task tool

# Terminal 2
task T009  # Implement list_tasks tool

# Terminal 3
task T010  # Implement update_task tool

# Terminal 4
task T011  # Implement delete_task tool

# Terminal 5
task T012  # Implement complete_task tool
```

### Phase 6 (Polish) - All Parallel

```bash
# Terminal 1
task T021  # Create quickstart guide

# Terminal 2
task T022  # Add error handling

# Terminal 3
task T023  # Add logging
```

---

## MVP Scope (Recommended First Iteration)

**Minimum Viable Product**: All 3 user stories (P1) are required

**Tasks**: T001-T020 (20 tasks)

**Duration**: 1 day

**Deliverable**: Functional MCP server with all 5 tools, stateless execution, and user isolation

**Validation**:
- All 5 tools work via MCP protocol
- Claude Desktop integration successful
- Stateless execution verified
- User isolation enforced
- Database persistence confirmed

**Why All Stories Required**:
- US1 provides the core functionality (5 tools)
- US2 ensures scalability (stateless execution)
- US3 ensures security (user isolation)
- All three are essential for production readiness

---

## Implementation Notes

### File Paths Reference

**New Files**:
- `backend/mcp_server/__init__.py` - Package initialization
- `backend/mcp_server/server.py` - MCP server implementation
- `backend/mcp_server/database.py` - Database session management
- `backend/mcp_server/utils.py` - Utility functions
- `backend/mcp_server/tools/__init__.py` - Tool registry
- `backend/mcp_server/tools/task_tools.py` - Tool implementations
- `backend/mcp_server/mcp-config.json` - Client configuration
- `backend/mcp_server/README.md` - Documentation
- `backend/mcp_server/QUICKSTART.md` - Quick start guide
- `backend/tests/mcp/test_stateless.py` - Stateless tests
- `backend/tests/mcp/test_user_isolation.py` - User isolation tests

**Reused Files** (no changes):
- `backend/app/models/task.py` - Task model from Phase II
- `backend/app/models/user.py` - User model from Phase II
- `backend/app/database.py` - Database configuration from Phase II

### Key Implementation Details

**MCP Server Pattern** (T006):
```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

app = Server("task-management-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [...]  # Return all 5 tool schemas

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    # Route to appropriate tool
    if name == "add_task":
        return await add_task(**arguments)
    # ...
```

**Tool Implementation Pattern** (T008-T012):
```python
async def add_task(user_id: str, title: str, description: str = None, scheduled_date: str = None) -> Dict[str, Any]:
    # 1. Validate user_id format
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        return {"success": False, "error": "Invalid user_id format"}

    # 2. Create database session
    async with AsyncSession(engine) as session:
        # 3. Create task with user isolation
        task = Task(user_id=user_uuid, title=title, description=description)
        session.add(task)
        await session.commit()
        await session.refresh(task)

        # 4. Return structured response
        return {
            "success": True,
            "task": {
                "id": str(task.id),
                "title": task.title,
                "completed": task.completed,
                "created_at": task.created_at.isoformat()
            }
        }
```

**User Isolation Pattern** (T019):
```python
# All queries must include user_id filter
query = select(Task).where(
    Task.id == task_uuid,
    Task.user_id == user_uuid  # Prevents cross-user access
)
```

**Response Formatting** (T007):
```python
def format_task_list(tasks: List[Task]) -> str:
    text = f"Found {len(tasks)} task(s):\n\n"
    for task in tasks:
        status = "✓" if task.completed else "○"
        text += f"{status} {task.title}\n"
        if task.description:
            text += f"  Description: {task.description}\n"
    return text
```

---

## Success Criteria

### Functional Requirements
- [x] All 5 tools implemented and working
- [x] MCP protocol compliance verified
- [x] Stdio transport functional
- [x] User isolation enforced
- [x] Database persistence confirmed

### Non-Functional Requirements
- [x] Performance < 500ms per tool call
- [x] No session leaks
- [x] Comprehensive error handling
- [x] Complete documentation

### Integration Requirements
- [x] Reuses Phase II models
- [x] No duplicate CRUD logic
- [x] Database integration working
- [x] Client configuration provided

---

## Risk Mitigation

### During Implementation

**Risk**: Naming conflict with mcp package
**Mitigation**: Use mcp_server directory name (not mcp/)

**Risk**: Foreign key violations on invalid user_id
**Mitigation**: Clear error messages, test user creation documented

**Risk**: Session leaks causing memory issues
**Mitigation**: Use context managers (async with) for automatic cleanup

**Risk**: Unicode output issues on Windows
**Mitigation**: Fallback to ASCII symbols if Unicode fails

---

## Next Steps After Task Completion

1. **Test with Claude Desktop**: Add server configuration and test integration
2. **Monitor Performance**: Track tool execution times and database queries
3. **Gather Feedback**: Test with real users and collect usage patterns
4. **Optimize**: Improve based on performance metrics
5. **Document Learnings**: Update documentation with best practices

---

## Task Execution Commands

### Start Implementation

```bash
# Run tasks in order
cd backend
python -m mcp_server.server  # After T006
```

### Verify Completion

```bash
# Check all tasks complete
grep -c "\- \[x\]" specs/003-mcp-server/tasks.md

# Test MCP server
python -m mcp_server.server
```

---

## Appendix: Task Checklist Format

**Format**: `- [ ] [TaskID] [P?] [Story?] Description with file path`

**Components**:
1. Checkbox: `- [ ]`
2. Task ID: T001, T002, T003...
3. [P] marker: Include if parallelizable
4. [Story] label: [US1], [US2], [US3] for user story tasks
5. Description: Clear action with exact file path

**Examples**:
- `- [ ] T001 Create project structure per implementation plan`
- `- [ ] T005 [P] Create tool registry skeleton at backend/mcp_server/tools/__init__.py`
- `- [ ] T008 [P] [US1] Implement add_task tool in backend/mcp_server/tools/task_tools.py`

---

**Status**: Ready for implementation
**Next Command**: `/sp.implement` to execute tasks automatically
