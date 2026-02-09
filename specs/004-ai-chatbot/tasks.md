# Tasks: AI-Native Todo Chatbot

**Input**: Design documents from `/specs/004-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, contracts/, research.md, quickstart.md

**Tests**: Tests are OPTIONAL and not included in this task list as they were not explicitly requested in the specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown below follow web application structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [ ] T001 Install frontend dependencies: `npm install @openai/chatkit` in frontend/
- [ ] T002 Install backend dependencies: `pip install openai-agents-sdk mcp-sdk` in backend/
- [ ] T003 [P] Add NEXT_PUBLIC_CHAT_ENABLED=true to frontend/.env.local
- [ ] T004 [P] Add OPENAI_API_KEY and CHAT_CONTEXT_LIMIT=20 to backend/.env
- [ ] T005 [P] Create frontend/components/chat/ directory structure
- [ ] T006 [P] Create backend/src/services/ directory for AI services
- [ ] T007 [P] Create backend/tests/mcp/ directory for MCP tool tests
- [ ] T008 [P] Create backend/tests/integration/ directory for chat integration tests

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Schema & Models

- [ ] T009 Create Alembic migration for conversations table in backend/alembic/versions/
- [ ] T010 Create Alembic migration for messages table in backend/alembic/versions/
- [ ] T011 Run database migrations: `alembic upgrade head`
- [ ] T012 [P] Create Conversation model in backend/src/models/conversation.py
- [ ] T013 [P] Create Message model with MessageRole enum in backend/src/models/message.py
- [ ] T014 Verify database tables and indexes created correctly

### MCP Tools Foundation

- [ ] T015 [P] Implement create_task MCP tool in backend/src/services/mcp_tools.py
- [ ] T016 [P] Implement list_tasks MCP tool in backend/src/services/mcp_tools.py
- [ ] T017 [P] Implement get_task MCP tool in backend/src/services/mcp_tools.py
- [ ] T018 [P] Implement update_task MCP tool in backend/src/services/mcp_tools.py
- [ ] T019 [P] Implement delete_task MCP tool in backend/src/services/mcp_tools.py
- [ ] T020 [P] Implement toggle_task_completion MCP tool in backend/src/services/mcp_tools.py
- [ ] T021 Create MCP tool registry and initialization in backend/src/services/mcp_tools.py

### AI Agent Service

- [ ] T022 Initialize OpenAI Agents SDK in backend/src/services/ai_agent.py
- [ ] T023 Implement conversation context loading (last 20 messages) in backend/src/services/ai_agent.py
- [ ] T024 Implement tool execution handler in backend/src/services/ai_agent.py
- [ ] T025 Implement AI response generation with tool results in backend/src/services/ai_agent.py

### Chat API Endpoint

- [ ] T026 Create chat endpoint with JWT authentication in backend/src/api/chat.py
- [ ] T027 Implement conversation creation logic in backend/src/api/chat.py
- [ ] T028 Implement message persistence (user + assistant) in backend/src/api/chat.py
- [ ] T029 Implement conversation timestamp update in backend/src/api/chat.py
- [ ] T030 Add error handling for AI failures in backend/src/api/chat.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create Todos via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Enable users to create todo tasks using natural language commands in chat interface

**Independent Test**: User opens /chat, types "Create a task to buy groceries", task appears in database and chat confirms creation

### Frontend Implementation

- [ ] T031 [P] [US1] Create ChatPage component (Server Component) in frontend/app/chat/page.tsx
- [ ] T032 [P] [US1] Create ChatWindow component (Client Component) in frontend/components/chat/ChatWindow.tsx
- [ ] T033 [P] [US1] Create ChatMessage component for message display in frontend/components/chat/ChatMessage.tsx
- [ ] T034 [P] [US1] Create ChatInput component for user input in frontend/components/chat/ChatInput.tsx
- [ ] T035 [US1] Create chat API client with JWT injection in frontend/lib/chat-api-client.ts
- [ ] T036 [US1] Implement conversation_id persistence (URL param + localStorage) in frontend/app/chat/page.tsx
- [ ] T037 [US1] Add chat route to navigation in frontend/app/layout.tsx
- [ ] T038 [US1] Apply brand color palette (#a47ec2, #F6E3BA, #000000) to chat components

### Integration & Validation

- [ ] T039 [US1] Test create task flow: type "Create task 'Buy milk'" → verify task created
- [ ] T040 [US1] Test task with description: "Create task 'Review PR' with description 'Check tests'" → verify both fields
- [ ] T041 [US1] Test ambiguous input: "I need to do something" → verify AI asks for clarification
- [ ] T042 [US1] Verify task appears in Phase II dashboard after creation via chat

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - View and Query Todos via Chat (Priority: P2)

**Goal**: Enable users to view and query existing tasks through natural language

**Independent Test**: User types "Show me my incomplete tasks" and receives formatted list of incomplete tasks

### Backend Enhancements

- [ ] T043 [US2] Enhance list_tasks tool to support filtering by completion status in backend/src/services/mcp_tools.py
- [ ] T044 [US2] Enhance get_task tool to return full task details in backend/src/services/mcp_tools.py
- [ ] T045 [US2] Add task formatting logic for readable display in backend/src/services/ai_agent.py

### Frontend Enhancements

- [ ] T046 [US2] Add task list rendering in chat messages in frontend/components/chat/ChatMessage.tsx
- [ ] T047 [US2] Implement task detail display formatting in frontend/components/chat/ChatMessage.tsx

### Integration & Validation

- [ ] T048 [US2] Test list incomplete tasks: "Show my incomplete tasks" → verify filtered list
- [ ] T049 [US2] Test list all tasks: "What do I need to do?" → verify all incomplete tasks shown
- [ ] T050 [US2] Test empty state: "Show my tasks" (no tasks) → verify helpful message
- [ ] T051 [US2] Test task details: "Show task details for task 5" → verify full details displayed

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Update and Complete Todos via Chat (Priority: P3)

**Goal**: Enable users to update, complete, and delete tasks via natural language

**Independent Test**: User types "Mark task 3 as complete" and task status updates successfully

### Backend Enhancements

- [ ] T052 [US3] Enhance update_task tool to support partial updates in backend/src/services/mcp_tools.py
- [ ] T053 [US3] Add confirmation logic for delete operations in backend/src/services/ai_agent.py
- [ ] T054 [US3] Implement task not found error handling in backend/src/services/mcp_tools.py

### Frontend Enhancements

- [ ] T055 [US3] Add confirmation dialog component for destructive actions in frontend/components/chat/ConfirmDialog.tsx
- [ ] T056 [US3] Implement optimistic UI updates for task completion in frontend/components/chat/ChatWindow.tsx

### Integration & Validation

- [ ] T057 [US3] Test mark complete: "Mark task 3 as done" → verify task completed
- [ ] T058 [US3] Test delete with confirmation: "Delete task 7" → verify confirmation prompt → verify deletion
- [ ] T059 [US3] Test update title: "Update task 4 title to 'New title'" → verify title changed
- [ ] T060 [US3] Test non-existent task: "Complete task 999" → verify helpful error message
- [ ] T061 [US3] Verify Phase II dashboard reflects changes made via chat

**Checkpoint**: All CRUD operations now available via chat interface

---

## Phase 6: User Story 4 - Conversation History and Context (Priority: P4)

**Goal**: Enable conversation continuity across sessions with context preservation

**Independent Test**: User creates task, closes browser, returns, references "the task I created earlier" and AI understands context

### Backend Enhancements

- [ ] T062 [US4] Implement GET /api/{user_id}/conversations endpoint in backend/src/api/chat.py
- [ ] T063 [US4] Implement GET /api/{user_id}/conversations/{id}/messages endpoint in backend/src/api/chat.py
- [ ] T064 [US4] Add pagination support for message history in backend/src/api/chat.py
- [ ] T065 [US4] Implement conversation title auto-generation from first message in backend/src/api/chat.py

### Frontend Enhancements

- [ ] T066 [US4] Implement conversation list sidebar in frontend/components/chat/ConversationList.tsx
- [ ] T067 [US4] Add conversation history loading on page load in frontend/app/chat/page.tsx
- [ ] T068 [US4] Implement "Load older messages" pagination in frontend/components/chat/ChatWindow.tsx
- [ ] T069 [US4] Add "New conversation" button in frontend/components/chat/ChatWindow.tsx

### Integration & Validation

- [ ] T070 [US4] Test conversation persistence: refresh browser → verify messages reload
- [ ] T071 [US4] Test context understanding: create task → "Mark that task complete" → verify AI understands reference
- [ ] T072 [US4] Test multiple conversations: start new conversation → verify separate context
- [ ] T073 [US4] Test server restart: simulate restart → send message → verify context preserved from database

**Checkpoint**: All user stories should now be independently functional with full conversation support

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T074 [P] Add loading states (skeleton loaders) to chat interface in frontend/components/chat/ChatWindow.tsx
- [ ] T075 [P] Add error boundary for chat failures in frontend/app/chat/error.tsx
- [ ] T076 [P] Implement retry logic for failed messages in frontend/lib/chat-api-client.ts
- [ ] T077 [P] Add ARIA labels for screen reader accessibility in frontend/components/chat/
- [ ] T078 [P] Implement keyboard navigation (Tab, Enter, Escape) in frontend/components/chat/ChatInput.tsx
- [ ] T079 [P] Add rate limiting for chat endpoint in backend/src/api/chat.py
- [ ] T080 [P] Add logging for AI tool executions in backend/src/services/mcp_tools.py
- [ ] T081 [P] Optimize database queries with connection pooling in backend/src/models/
- [ ] T082 [P] Add performance monitoring for chat response times in backend/src/api/chat.py
- [ ] T083 Verify WCAG 2.1 Level AA compliance for chat UI
- [ ] T084 Run quickstart.md validation scenarios
- [ ] T085 Update documentation with chat feature usage in docs/

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Builds on US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Builds on US1+US2 but independently testable
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Enhances all stories but independently testable

### Within Each User Story

- Frontend and backend tasks within a story can run in parallel (marked with [P])
- Integration & validation tasks run after implementation tasks complete
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Frontend and backend tasks within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch frontend and backend tasks together:
Task: "Create ChatPage component in frontend/app/chat/page.tsx"
Task: "Create ChatWindow component in frontend/components/chat/ChatWindow.tsx"
Task: "Create ChatMessage component in frontend/components/chat/ChatMessage.tsx"
Task: "Create ChatInput component in frontend/components/chat/ChatInput.tsx"

# These can all run simultaneously as they're in different files
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (frontend + backend)
   - Developer B: User Story 2 (frontend + backend)
   - Developer C: User Story 3 (frontend + backend)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Tests are OPTIONAL and not included as they were not explicitly requested in the specification
