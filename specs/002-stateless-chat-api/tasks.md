# Tasks: Stateless Chat API with Persistence

**Input**: Design documents from `/specs/002-stateless-chat-api/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat-api.openapi.yaml

**Tests**: Tests are NOT explicitly requested in the specification, so test tasks are excluded from this implementation plan.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

This is a web application with backend component:
- Backend: `backend/src/`, `backend/tests/`, `backend/migrations/`
- Frontend: Not in scope for this feature (separate feature: 003-frontend-ui-integration)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and environment configuration

- [x] T001 Update backend/requirements.txt with new dependencies (openai>=1.0.0, tiktoken>=0.5.0, tenacity>=8.2.0)
- [x] T002 [P] Update backend/.env.example with OPENAI_API_KEY, OPENAI_DEFAULT_MODEL, OPENAI_MAX_RETRIES, OPENAI_TIMEOUT
- [x] T003 [P] Update backend/src/core/config.py to add OpenAI configuration settings (OPENAI_API_KEY, OPENAI_DEFAULT_MODEL, etc.)
- [x] T004 Install new dependencies in backend environment (pip install -r requirements.txt)

**Checkpoint**: Environment configured with OpenAI credentials

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Create Alembic migration file backend/migrations/versions/002_add_conversations_messages.py for conversations and messages tables
- [x] T006 Implement conversations table schema in migration (id, user_id, title, model, system_prompt, total_tokens, created_at, updated_at) with indexes
- [x] T007 Implement messages table schema in migration (id, conversation_id, role, content, sequence, token_count, model, finish_reason, created_at) with indexes and constraints
- [x] T008 Run Alembic migration to create tables (alembic upgrade head)
- [x] T009 [P] Create Conversation SQLModel in backend/src/models/conversation.py with all fields, relationships, and validation
- [x] T010 [P] Create Message SQLModel in backend/src/models/message.py with MessageRole enum, all fields, relationships, and validation
- [x] T011 [P] Create ChatRequest Pydantic schema in backend/src/schemas/chat.py (message: str, conversation_id: Optional[UUID])
- [x] T012 [P] Create ChatResponse Pydantic schema in backend/src/schemas/chat.py (conversation_id, user_message, assistant_message, tokens_used)
- [x] T013 [P] Create ConversationSummary Pydantic schema in backend/src/schemas/conversation.py for list endpoint
- [x] T014 [P] Create ConversationDetail Pydantic schema in backend/src/schemas/conversation.py for get endpoint
- [x] T015 Verify existing JWT middleware in backend/src/middleware/auth.py works for chat endpoints (no modifications needed per research.md)

**Checkpoint**: Foundation ready - database tables created, models defined, JWT middleware verified

---

## Phase 3: User Story 1 - Send Chat Message and Receive AI Response (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can send natural language messages and receive AI responses with full conversation history context

**Independent Test**: Authenticate user, send POST to /api/{user_id}/chat with message, verify AI response returned with conversation_id

**Note**: This user story inherently satisfies User Story 2 (conversation continuity via stateless DB reconstruction) and User Story 3 (user isolation via JWT validation)

### Core Services & Repositories

- [x] T016 [P] [US1] Create ConversationRepository in backend/src/repositories/conversation_repo.py with create_conversation, get_conversation, get_user_conversations, update_conversation_tokens methods
- [x] T017 [P] [US1] Create MessageRepository in backend/src/repositories/message_repo.py with add_message, get_conversation_messages, messages_to_openai_format methods
- [x] T018 [US1] Create OpenAIService in backend/src/services/ai_service.py with count_tokens, count_messages_tokens, truncate_messages_to_fit, create_chat_completion methods using tiktoken and tenacity retry
- [x] T019 [US1] Create ConversationService in backend/src/services/conversation_service.py with business logic for creating conversations and managing conversation flow
- [x] T020 [US1] Create MessageService in backend/src/services/message_service.py with business logic for saving and retrieving messages

### Chat API Endpoint

- [x] T021 [US1] Create chat_router.py in backend/src/routers/ and implement POST /api/{user_id}/chat endpoint with JWT validation, user_id verification, message persistence, OpenAI call, response persistence
- [x] T022 [US1] Implement automatic conversation creation in chat endpoint when conversation_id is not provided
- [x] T023 [US1] Implement conversation context reconstruction from database in chat endpoint (load last 50 messages, convert to OpenAI format)
- [x] T024 [US1] Implement user message persistence BEFORE OpenAI API call in chat endpoint (ensures no message loss)
- [x] T025 [US1] Implement AI response persistence AFTER OpenAI API call in chat endpoint (ensures consistency)
- [x] T026 [US1] Add user_id validation in chat endpoint (verify URL user_id matches JWT token user_id, return 403 on mismatch)
- [x] T027 [US1] Add message content validation in chat endpoint (non-empty, max 10,000 characters)

### Conversation Management Endpoints

- [x] T028 [P] [US1] Create conversation_router.py in backend/src/routers/ and implement GET /api/{user_id}/conversations endpoint to list user's conversations
- [x] T029 [P] [US1] Implement GET /api/{user_id}/conversations/{conversation_id} endpoint to get conversation with message history
- [x] T030 [P] [US1] Implement DELETE /api/{user_id}/conversations/{conversation_id} endpoint to delete conversation

### Router Registration

- [x] T031 [US1] Register chat_router and conversation_router in backend/src/main.py

### MCP Tools Implementation

**Note**: MCP tools are required per research.md decision - they enable task manipulation via natural language

- [x] T032 [P] [US1] Create mcp_tools directory structure in backend/src/mcp_tools/ with __init__.py
- [x] T033 [P] [US1] Implement create_task MCP tool in backend/src/mcp_tools/task_tools.py that calls POST /api/{user_id}/tasks endpoint
- [x] T034 [P] [US1] Implement list_tasks MCP tool in backend/src/mcp_tools/task_tools.py that calls GET /api/{user_id}/tasks endpoint
- [x] T035 [P] [US1] Implement get_task MCP tool in backend/src/mcp_tools/task_tools.py that calls GET /api/{user_id}/tasks/{task_id} endpoint
- [x] T036 [P] [US1] Implement complete_task MCP tool in backend/src/mcp_tools/task_tools.py that calls PATCH /api/{user_id}/tasks/{task_id}/complete endpoint
- [x] T037 [P] [US1] Implement delete_task MCP tool in backend/src/mcp_tools/task_tools.py that calls DELETE /api/{user_id}/tasks/{task_id} endpoint
- [x] T038 [US1] Create MCP tool registry in backend/src/mcp_tools/registry.py that registers all 5 tools with JSON schemas
- [x] T039 [US1] Integrate MCP tool execution into OpenAI service (pass tools to chat completion API, handle tool calls, execute tools, return results to AI)

**Checkpoint**: User Story 1 complete - users can chat with AI, AI can manipulate tasks via MCP tools, conversations persist across sessions, users are isolated

---

## Phase 4: User Story 4 - Graceful Error Handling and Recovery (Priority: P3)

**Goal**: When errors occur (AI service unavailable, database errors), users receive clear feedback and can retry without losing data

**Independent Test**: Simulate AI service failure, verify user message saved and clear error returned; simulate database failure, verify appropriate error handling

**Note**: Basic error handling is already in US1 implementation. This phase adds enhanced error handling and recovery mechanisms.

### Enhanced Error Handling

- [x] T040 [P] [US4] Add structured error response models in backend/src/schemas/error.py (ErrorResponse with error, detail, field)
- [x] T041 [P] [US4] Implement custom exception classes in backend/src/core/exceptions.py (OpenAIServiceError, DatabaseError, ValidationError)
- [x] T042 [US4] Add global exception handler in backend/src/main.py for custom exceptions with user-friendly error messages
- [x] T043 [US4] Enhance OpenAI service error handling in backend/src/services/ai_service.py to catch and wrap OpenAI API errors with context
- [x] T044 [US4] Add database transaction rollback logic in chat endpoint for partial failure scenarios (AI call fails after user message saved)
- [x] T045 [US4] Implement idempotency check in chat endpoint to handle duplicate message submissions gracefully
- [x] T046 [US4] Add timeout handling for OpenAI API calls in backend/src/services/ai_service.py (60s timeout with clear error message)
- [x] T047 [US4] Add rate limit handling in OpenAI service with exponential backoff retry (already partially implemented via tenacity, enhance error messages)

### Logging and Monitoring

- [x] T048 [P] [US4] Add structured logging for chat endpoint operations in backend/src/routers/chat_router.py (request received, message saved, AI called, response saved, errors)
- [x] T049 [P] [US4] Add structured logging for MCP tool executions in backend/src/mcp_tools/task_tools.py (tool called, endpoint called, result received, errors)
- [x] T050 [P] [US4] Add performance logging for database queries in repositories (query time, row count)

**Checkpoint**: Enhanced error handling complete - all failure scenarios handled gracefully with clear user feedback

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final validation

- [x] T051 [P] Add API documentation comments to all endpoints in chat_router.py and conversation_router.py
- [x] T052 [P] Add docstrings to all service methods in ai_service.py, conversation_service.py, message_service.py
- [x] T053 [P] Add docstrings to all repository methods in conversation_repo.py, message_repo.py
- [x] T054 [P] Add docstrings to all MCP tool functions in task_tools.py
- [ ] T055 Verify OpenAPI documentation at /docs includes all new chat endpoints with correct schemas
- [ ] T056 Run quickstart.md validation (follow all steps in quickstart guide to verify setup works)
- [ ] T057 Verify Phase II endpoints still functional (run existing task API tests to ensure backward compatibility)
- [ ] T058 Performance validation: Verify chat response time <3s under normal load
- [ ] T059 Performance validation: Verify database query latency <200ms for loading 50 messages
- [ ] T060 Security validation: Verify JWT validation works on all chat endpoints (test with invalid token, expired token, mismatched user_id)
- [ ] T061 Security validation: Verify user isolation (attempt to access another user's conversation, verify 403 Forbidden)
- [ ] T062 Code cleanup: Remove any debug logging, commented code, or TODO markers
- [x] T063 Update backend/.env.example with complete configuration example including all new environment variables

**Checkpoint**: Feature complete, documented, validated, and ready for deployment

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion - This is the MVP
- **User Story 4 (Phase 4)**: Depends on User Story 1 completion (enhances existing error handling)
- **Polish (Phase 5)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
  - **Note**: User Story 2 (conversation continuity) and User Story 3 (user isolation) are architectural properties satisfied by US1's stateless design and JWT validation
- **User Story 4 (P3)**: Depends on User Story 1 completion - Enhances error handling

### Within Each User Story

**User Story 1 execution order**:
1. Repositories and services (T016-T020) - can run in parallel
2. Chat endpoint core (T021-T027) - sequential, depends on services
3. Conversation management endpoints (T028-T030) - can run in parallel with chat endpoint
4. Router registration (T031) - depends on routers being created
5. MCP tools (T032-T039) - can start in parallel with endpoints, integration (T039) depends on all tools

**User Story 4 execution order**:
1. Error models and exceptions (T040-T041) - can run in parallel
2. Error handling enhancements (T042-T047) - sequential, depends on exceptions
3. Logging (T048-T050) - can run in parallel

### Parallel Opportunities

**Phase 1 (Setup)**: T002, T003 can run in parallel

**Phase 2 (Foundational)**:
- T009, T010 (models) can run in parallel
- T011, T012, T013, T014 (schemas) can run in parallel after models
- T015 (JWT verification) can run in parallel with models/schemas

**Phase 3 (User Story 1)**:
- T016, T017 (repositories) can run in parallel
- T028, T029, T030 (conversation endpoints) can run in parallel
- T033, T034, T035, T036, T037 (MCP tools) can run in parallel

**Phase 4 (User Story 4)**:
- T040, T041 (error models) can run in parallel
- T048, T049, T050 (logging) can run in parallel

**Phase 5 (Polish)**:
- T051, T052, T053, T054 (documentation) can run in parallel
- T058, T059, T060, T061 (validation) can run in parallel

---

## Parallel Example: User Story 1 Core Services

```bash
# Launch all repositories together:
Task: "Create ConversationRepository in backend/src/repositories/conversation_repo.py"
Task: "Create MessageRepository in backend/src/repositories/message_repo.py"

# Launch all MCP tools together:
Task: "Implement create_task MCP tool in backend/src/mcp_tools/task_tools.py"
Task: "Implement list_tasks MCP tool in backend/src/mcp_tools/task_tools.py"
Task: "Implement get_task MCP tool in backend/src/mcp_tools/task_tools.py"
Task: "Implement complete_task MCP tool in backend/src/mcp_tools/task_tools.py"
Task: "Implement delete_task MCP tool in backend/src/mcp_tools/task_tools.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T004)
2. Complete Phase 2: Foundational (T005-T015) - CRITICAL
3. Complete Phase 3: User Story 1 (T016-T039)
4. **STOP and VALIDATE**: Test chat endpoint independently
   - Send message without conversation_id → new conversation created
   - Send message with conversation_id → conversation continues
   - Restart server → send message → verify context preserved
   - Test MCP tools → "Create a task called Test" → verify task created
   - Test user isolation → attempt to access another user's conversation → verify 403
5. Deploy/demo MVP

**MVP Delivers**:
- ✅ Users can chat with AI assistant
- ✅ AI can manipulate tasks via natural language
- ✅ Conversations persist across sessions (stateless architecture)
- ✅ Users are isolated (JWT validation)
- ✅ Basic error handling

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 4 → Test independently → Deploy/Demo (Enhanced error handling)
4. Polish → Final validation → Production ready

### Parallel Team Strategy

With multiple developers:

1. **Team completes Setup + Foundational together** (T001-T015)
2. **Once Foundational is done, split work**:
   - Developer A: Repositories & Services (T016-T020)
   - Developer B: Chat endpoint (T021-T027)
   - Developer C: Conversation endpoints (T028-T031)
   - Developer D: MCP tools (T032-T039)
3. **Integration**: Developer A integrates all components
4. **Validation**: Team validates MVP together
5. **User Story 4**: Developer A or B adds enhanced error handling
6. **Polish**: Team completes documentation and validation together

---

## Task Summary

**Total Tasks**: 63
- Phase 1 (Setup): 4 tasks
- Phase 2 (Foundational): 11 tasks
- Phase 3 (User Story 1 - MVP): 24 tasks
- Phase 4 (User Story 4): 11 tasks
- Phase 5 (Polish): 13 tasks

**Parallel Opportunities**: 28 tasks marked [P] can run in parallel within their phase

**MVP Scope**: Phases 1-3 (39 tasks) deliver a fully functional chat API with MCP tools

**User Story Coverage**:
- User Story 1 (P1): Phase 3 - Core chat functionality ✅
- User Story 2 (P2): Satisfied by stateless architecture in Phase 3 ✅
- User Story 3 (P2): Satisfied by JWT validation in Phase 3 ✅
- User Story 4 (P3): Phase 4 - Enhanced error handling ✅

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [US1] label maps task to User Story 1 for traceability
- [US4] label maps task to User Story 4 for traceability
- User Story 2 and 3 are architectural properties, not separate implementation phases
- MCP tools are required per research.md - they enable the core value proposition
- Tests are NOT included as they were not explicitly requested in the specification
- Commit after each task or logical group
- Stop at any checkpoint to validate independently
- Follow quickstart.md for environment setup and testing procedures
