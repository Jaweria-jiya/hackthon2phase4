# SPEC 3: MCP Server + Task Tools

## Overview

**Feature**: Standalone MCP (Model Context Protocol) server that exposes Phase II task management functionality as MCP tools.

**Goal**: Enable any MCP-compatible client (Claude Desktop, IDEs, custom applications) to interact with the task management system through a standardized protocol.

## User Stories

### US1: MCP Client Integration (P1)
**As a** developer using Claude Desktop
**I want** to access task management tools via MCP protocol
**So that** I can manage tasks through natural language without using the REST API

**Acceptance Criteria**:
- MCP server runs as standalone process
- Server exposes 5 task management tools
- Tools are discoverable via MCP protocol
- Claude Desktop can connect and use tools
- All operations persist to database

### US2: Stateless Tool Execution (P1)
**As a** system architect
**I want** each tool call to be stateless
**So that** the server is scalable and reliable

**Acceptance Criteria**:
- Each tool call creates new database session
- No shared state between calls
- Automatic connection pooling
- Clean error handling per call

### US3: User Isolation (P1)
**As a** security engineer
**I want** all tool calls to enforce user isolation
**So that** users can only access their own data

**Acceptance Criteria**:
- user_id required parameter on all tools
- All database queries filter by user_id
- UUID validation on all IDs
- No cross-user data leakage

## Functional Requirements

### FR1: MCP Server Setup
- Server implements MCP protocol specification
- Uses stdio transport for client communication
- Supports tool listing and execution
- Returns structured responses

### FR2: Tool Registry
- 5 tools registered with JSON schemas:
  - `add_task` - Create new task
  - `list_tasks` - List tasks with optional filtering
  - `update_task` - Modify task details
  - `delete_task` - Remove task permanently
  - `complete_task` - Toggle completion status

### FR3: Task Wrapper Services
- Tools wrap Phase II task CRUD operations
- Reuse existing database models
- No duplicate business logic
- Direct database access via SQLModel

### FR4: Input/Output Normalization
- All tools accept JSON parameters
- All tools return structured responses
- Success/error format standardized
- Human-readable output formatting

## Non-Functional Requirements

### NFR1: Performance
- Tool execution < 500ms under normal load
- Database query latency < 200ms
- Connection pooling for efficiency

### NFR2: Reliability
- Graceful error handling
- No data loss on failures
- Automatic session cleanup

### NFR3: Security
- User ID validation on every call
- SQL injection protection via ORM
- No sensitive data in error messages

### NFR4: Maintainability
- Clear separation from REST API
- Reuses Phase II models
- Comprehensive documentation

## Technical Constraints

- Must use MCP SDK (mcp package)
- Must reuse Phase II SQLModel models
- Must not duplicate CRUD logic
- Must support stdio transport
- Python 3.11+

## Out of Scope

- Authentication layer (user_id passed as parameter)
- HTTP transport (stdio only)
- Tool versioning
- Rate limiting
- Caching layer

## Success Metrics

- All 5 tools functional
- 100% test coverage for tools
- Claude Desktop integration working
- Zero duplicate CRUD logic
- Documentation complete

## Dependencies

- Phase II task management API (complete)
- MCP SDK installed
- PostgreSQL database
- SQLModel ORM

## Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| MCP protocol changes | High | Pin SDK version, monitor updates |
| Naming conflict with mcp package | Medium | Use mcp_server directory name |
| User ID validation overhead | Low | Cache validation results |
| Database connection leaks | Medium | Use context managers, connection pooling |

## Timeline

- Research & Design: 2 hours
- Implementation: 4 hours
- Testing: 2 hours
- Documentation: 2 hours
- **Total**: 10 hours

## Approval

- [ ] Product Owner
- [ ] Tech Lead
- [ ] Security Review
- [ ] Architecture Review
