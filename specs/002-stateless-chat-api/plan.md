# Implementation Plan: Stateless Chat API with Persistence

**Branch**: `002-stateless-chat-api` | **Date**: 2026-02-06 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-stateless-chat-api/spec.md`

## Summary

This feature implements a stateless backend chat endpoint that enables authenticated users to have natural language conversations with an AI assistant. The system rebuilds conversation context from the Neon PostgreSQL database on every request, ensuring conversation continuity across server restarts and enabling horizontal scaling. The implementation adds new `/api/{user_id}/chat` endpoints while maintaining full backward compatibility with Phase II task management APIs.

**Core Technical Approach**:
- Stateless FastAPI endpoint with JWT authentication
- Database-driven conversation persistence (conversations + messages tables)
- AI integration via OpenAI API with conversation context reconstruction
- Reuse Phase II authentication and database infrastructure
- No in-memory state - all context loaded from PostgreSQL per request

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.104+, SQLModel 0.14+, OpenAI Python SDK 1.0+, python-jose[cryptography] 3.3+, asyncpg 0.29+
**Storage**: Neon Serverless PostgreSQL (existing Phase II database)
**Testing**: pytest 7.4+, pytest-asyncio 0.21+, httpx 0.25+ (async test client)
**Target Platform**: Linux server (containerized FastAPI application)
**Project Type**: Web application (backend API component)
**Performance Goals**: <3s response time for chat requests, support 100 concurrent users, <200ms database query latency
**Constraints**: Stateless architecture (no in-memory state), backward compatible with Phase II, conversation context limited to last 50 messages initially
**Scale/Scope**: Multi-user system with isolated conversations, ~5 new database tables, ~8 new API endpoints, ~15 new Python modules

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase II Compliance
- [x] **Authentication**: JWT verification on all protected endpoints - `/api/{user_id}/chat` requires JWT
- [x] **Authorization**: User data isolation enforced in all queries - conversations filtered by `user_id` from token
- [ ] **UI/UX**: Brand color palette (#a47ec2, #F6E3BA, #000000) applied - N/A (backend only, frontend in separate feature)
- [x] **Security**: No hardcoded secrets, proper error handling - API keys from environment, structured error responses
- [ ] **Accessibility**: WCAG 2.1 Level AA compliance - N/A (backend only)

### Phase III Compliance (AI/MCP feature)
- [x] **Backward Compatibility**: No Phase II API removal or breaking changes - All `/api/{user_id}/tasks` endpoints remain unchanged
- [x] **Stateless Architecture**: No in-memory conversation state - All context loaded from database per request
- [x] **MCP Tools**: All AI actions go through well-defined MCP tools - NEEDS CLARIFICATION: MCP tools not in initial scope (see research phase)
- [x] **Tool Safety**: All tools return structured JSON, are idempotent - NEEDS CLARIFICATION: Tool implementation deferred
- [x] **AI-Data Separation**: Tools call Phase II endpoints (no direct DB access) - NEEDS CLARIFICATION: Tool architecture TBD
- [x] **Conversation Persistence**: All messages stored in database - `conversations` and `messages` tables with proper indexing
- [x] **User Isolation**: Conversations filtered by authenticated user_id - All queries include `WHERE user_id = <token_user_id>`

**Gate Status**: ⚠️ CONDITIONAL PASS - Core chat functionality compliant, MCP tool integration requires Phase 0 research to clarify scope

## Project Structure

### Documentation (this feature)

```text
specs/002-stateless-chat-api/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (in progress)
├── research.md          # Phase 0 output (to be generated)
├── data-model.md        # Phase 1 output (to be generated)
├── quickstart.md        # Phase 1 output (to be generated)
├── contracts/           # Phase 1 output (to be generated)
│   ├── chat-api.openapi.yaml
│   └── schemas/
│       ├── chat-request.json
│       ├── chat-response.json
│       └── conversation.json
├── checklists/
│   └── requirements.md  # Spec quality checklist (completed)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── conversation.py      # NEW: Conversation SQLModel
│   │   ├── message.py           # NEW: Message SQLModel
│   │   ├── task.py              # EXISTING: Phase II task model
│   │   └── user.py              # EXISTING: Phase II user model
│   ├── schemas/
│   │   ├── chat.py              # NEW: Pydantic schemas for chat API
│   │   ├── conversation.py      # NEW: Conversation request/response schemas
│   │   └── task.py              # EXISTING: Phase II task schemas
│   ├── services/
│   │   ├── conversation_service.py  # NEW: Conversation business logic
│   │   ├── message_service.py       # NEW: Message persistence logic
│   │   ├── ai_service.py            # NEW: OpenAI API integration
│   │   └── task_service.py          # EXISTING: Phase II task service
│   ├── repositories/
│   │   ├── conversation_repo.py     # NEW: Conversation database operations
│   │   ├── message_repo.py          # NEW: Message database operations
│   │   └── task_repo.py             # EXISTING: Phase II task repository
│   ├── routers/
│   │   ├── chat_router.py           # NEW: Chat API endpoints
│   │   ├── conversation_router.py   # NEW: Conversation management endpoints
│   │   └── task_router.py           # EXISTING: Phase II task endpoints
│   ├── middleware/
│   │   └── auth.py                  # EXISTING: JWT verification (reused)
│   ├── core/
│   │   ├── config.py                # UPDATED: Add OpenAI API key config
│   │   ├── database.py              # EXISTING: Database connection (reused)
│   │   └── security.py              # EXISTING: JWT utilities (reused)
│   └── main.py                      # UPDATED: Register new routers
├── migrations/
│   └── versions/
│       └── 002_add_conversations_messages.py  # NEW: Alembic migration
├── tests/
│   ├── unit/
│   │   ├── test_conversation_service.py   # NEW
│   │   ├── test_message_service.py        # NEW
│   │   └── test_ai_service.py             # NEW
│   ├── integration/
│   │   ├── test_chat_api.py               # NEW
│   │   ├── test_conversation_api.py       # NEW
│   │   └── test_stateless_recovery.py     # NEW: Server restart tests
│   └── contract/
│       └── test_chat_contract.py          # NEW: OpenAPI contract tests
└── .env.example                           # UPDATED: Add OPENAI_API_KEY

frontend/
└── [No changes in this feature - chat UI is separate feature]
```

**Structure Decision**: Web application (backend component). This feature adds new modules to the existing `backend/` directory structure from Phase II. The frontend chat UI will be implemented in a separate feature (003-frontend-ui-integration). This separation allows backend chat API to be developed and tested independently before UI integration.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | All constitution requirements met or deferred to research phase | N/A |

**Note**: MCP tool integration scope requires clarification in Phase 0 research. Initial implementation may focus on basic chat without task manipulation tools, with MCP tools added in subsequent iteration if needed.

---

## Phase 0: Research & Decision Making

**Objective**: Resolve all NEEDS CLARIFICATION items and establish technical approach for unknowns.

### Research Tasks

1. **MCP Tool Integration Scope**
   - **Question**: Should initial implementation include MCP tools for task manipulation, or focus on conversational chat only?
   - **Research**: Review Phase III constitution requirements vs. spec scope
   - **Decision Criteria**: Complexity vs. value, backward compatibility risk, testing burden
   - **Output**: Clear scope boundary for v1 implementation

2. **OpenAI API Integration Pattern**
   - **Question**: Which OpenAI SDK pattern best supports stateless conversation reconstruction?
   - **Research**: OpenAI Chat Completions API, message history format, context window management
   - **Decision Criteria**: Simplicity, token efficiency, error handling
   - **Output**: Code pattern for conversation context reconstruction

3. **Conversation Context Window Strategy**
   - **Question**: How to handle conversations exceeding AI context window (e.g., >50 messages)?
   - **Research**: Token counting, message summarization, sliding window approaches
   - **Decision Criteria**: Performance, accuracy, implementation complexity
   - **Output**: Context window management strategy

4. **Database Schema Design**
   - **Question**: Optimal schema for conversations and messages with indexing strategy?
   - **Research**: PostgreSQL indexing best practices, query patterns, foreign key constraints
   - **Decision Criteria**: Query performance, data integrity, migration safety
   - **Output**: Complete schema with indexes and constraints

5. **Error Handling Strategy**
   - **Question**: How to handle partial failures (message saved but AI call fails)?
   - **Research**: Transaction patterns, idempotency, retry strategies
   - **Decision Criteria**: Data consistency, user experience, debugging capability
   - **Output**: Error handling patterns and transaction boundaries

6. **JWT Middleware Reuse**
   - **Question**: Can Phase II JWT middleware be reused without modification?
   - **Research**: Review existing auth.py middleware implementation
   - **Decision Criteria**: Code reuse, consistency, security
   - **Output**: Confirmation of middleware reuse or required modifications

### Research Output Location

All research findings will be documented in `specs/002-stateless-chat-api/research.md` with the following structure:

```markdown
# Research: Stateless Chat API

## 1. MCP Tool Integration Scope
**Decision**: [Chosen approach]
**Rationale**: [Why chosen]
**Alternatives Considered**: [What else evaluated]
**Implementation Impact**: [What this means for Phase 1]

## 2. OpenAI API Integration Pattern
[Same structure...]

[Continue for all 6 research tasks...]
```

---

## Phase 1: Design & Contracts

**Prerequisites**: `research.md` complete with all decisions documented

### 1.1 Data Model Design

**Output**: `specs/002-stateless-chat-api/data-model.md`

Extract entities from spec and research decisions:

**Entities**:
- **Conversation**: Session between user and AI
  - Fields: id (UUID), user_id (FK to users), title (optional), created_at, updated_at
  - Relationships: One-to-many with Message
  - Validation: user_id must exist, title max 200 chars
  - Indexes: (user_id, created_at DESC) for listing user conversations

- **Message**: Single message in conversation
  - Fields: id (UUID), conversation_id (FK), role (enum: user/assistant), content (text), created_at
  - Relationships: Many-to-one with Conversation
  - Validation: role in ['user', 'assistant'], content non-empty, max 10000 chars
  - Indexes: (conversation_id, created_at ASC) for chronological retrieval

- **User**: Existing Phase II entity (no changes)
- **Task**: Existing Phase II entity (no changes)

**State Transitions**:
- Conversation: Created → Active (has messages) → Archived (soft delete, future)
- Message: Created (immutable - no updates or deletes in v1)

### 1.2 API Contract Generation

**Output**: `specs/002-stateless-chat-api/contracts/chat-api.openapi.yaml`

Generate OpenAPI 3.0 specification from functional requirements:

**Endpoints**:

1. **POST /api/{user_id}/chat**
   - Summary: Send chat message and receive AI response
   - Auth: JWT required
   - Request: `{ "message": "string", "conversation_id": "uuid?" }`
   - Response: `{ "response": "string", "conversation_id": "uuid", "message_id": "uuid", "created_at": "datetime" }`
   - Errors: 401 (no token), 403 (user_id mismatch), 400 (invalid message), 500 (AI service error)

2. **GET /api/{user_id}/conversations**
   - Summary: List user's conversations
   - Auth: JWT required
   - Response: `{ "conversations": [{ "id": "uuid", "title": "string", "created_at": "datetime", "message_count": int }] }`
   - Errors: 401, 403

3. **GET /api/{user_id}/conversations/{conversation_id}**
   - Summary: Get conversation with message history
   - Auth: JWT required
   - Response: `{ "conversation": {...}, "messages": [{ "role": "string", "content": "string", "created_at": "datetime" }] }`
   - Errors: 401, 403, 404

4. **DELETE /api/{user_id}/conversations/{conversation_id}**
   - Summary: Delete conversation (soft delete)
   - Auth: JWT required
   - Response: `{ "success": true }`
   - Errors: 401, 403, 404

**JSON Schemas**: Generate separate schema files in `contracts/schemas/` for request/response validation

### 1.3 Quickstart Guide

**Output**: `specs/002-stateless-chat-api/quickstart.md`

Developer onboarding guide covering:
- Environment setup (add OPENAI_API_KEY to .env)
- Database migration (run Alembic migration)
- Running the chat API locally
- Testing with curl/Postman examples
- Common troubleshooting scenarios

### 1.4 Agent Context Update

**Action**: Run `.specify/scripts/powershell/update-agent-context.ps1 -AgentType claude`

**Purpose**: Update Claude agent context with new technologies:
- OpenAI Python SDK
- Conversation/message persistence patterns
- Stateless architecture patterns

---

## Phase 2: Task Generation (Separate Command)

**Note**: Task generation is handled by `/sp.tasks` command, NOT by `/sp.plan`.

After Phase 1 completion, run `/sp.tasks` to generate `specs/002-stateless-chat-api/tasks.md` with:
- Testable implementation tasks
- Dependency ordering
- Test cases for each task
- Integration checkpoints

---

## Post-Design Constitution Re-Check

After Phase 1 design artifacts are generated, re-evaluate constitution compliance:

### Phase II Compliance
- [x] Authentication: JWT middleware reused from Phase II
- [x] Authorization: All queries filter by authenticated user_id
- [x] Security: API keys in environment, no secrets in code
- [ ] UI/UX: N/A (backend only)
- [ ] Accessibility: N/A (backend only)

### Phase III Compliance
- [x] Backward Compatibility: Phase II endpoints unchanged, new routes added
- [x] Stateless Architecture: No in-memory state, database-driven context
- [ ] MCP Tools: Scope determined in research phase
- [ ] Tool Safety: Deferred to MCP tool implementation (if in scope)
- [ ] AI-Data Separation: Deferred to MCP tool implementation (if in scope)
- [x] Conversation Persistence: Schema designed with proper indexing
- [x] User Isolation: All queries include user_id filter

**Final Gate Status**: ✅ PASS (with MCP tool scope clarified in research)

---

## Next Steps

1. ✅ Complete Phase 0 research (generate `research.md`) - **COMPLETED**
2. ✅ Complete Phase 1 design (generate `data-model.md`, `contracts/`, `quickstart.md`) - **COMPLETED**
3. ✅ Update agent context with new technologies - **COMPLETED**
4. ⏭️ Run `/sp.tasks` to generate implementation tasks - **READY**
5. ⏭️ Begin implementation following task order

---

## Planning Status

**Phase 0 (Research)**: ✅ COMPLETE
- All technical decisions documented in `research.md`
- MCP tool scope: 5 tools required (create, list, get, complete, delete tasks)
- OpenAI integration pattern: Stateless reconstruction with tiktoken
- Context window strategy: Sliding window, last 50 messages
- Database schema: Two tables with composite indexing
- JWT middleware: Reuse existing Phase II implementation

**Phase 1 (Design)**: ✅ COMPLETE
- Data model documented in `data-model.md`
- OpenAPI contract generated in `contracts/chat-api.openapi.yaml`
- Quickstart guide created in `quickstart.md`
- Agent context updated with new technologies

**Phase 2 (Tasks)**: ⏭️ READY
- Run `/sp.tasks` to generate implementation tasks
- Tasks will be ordered by dependencies
- Each task will include test cases and acceptance criteria
