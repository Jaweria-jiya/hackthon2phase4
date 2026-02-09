# Tasks: OpenAI Agents SDK Integration

**Feature**: 005-openai-agents-sdk
**Branch**: `005-openai-agents-sdk`
**Plan**: [plan.md](./plan.md)
**Spec**: [spec.md](./spec.md)

---

## Overview

This task list implements the Agent Reasoning Layer that enables natural language task management through conversational AI. Tasks are organized by user story to enable independent implementation and testing.

**Implementation Strategy**: MVP-first approach
- **MVP**: User Story 1 (P1) - Natural Language Task Management
- **Enhancement**: User Story 2 (P2) - Contextual Conversation
- **Polish**: User Story 3 (P3) - Intelligent Confirmations

---

## Task Summary

| Phase | User Story | Task Count | Parallelizable | Status |
|-------|------------|------------|----------------|--------|
| Phase 1 | Setup | 3 | 2 | Pending |
| Phase 2 | Foundational | 4 | 3 | Pending |
| Phase 3 | US1 (P1) - Natural Language Task Management | 8 | 5 | Pending |
| Phase 4 | US2 (P2) - Contextual Conversation | 4 | 2 | Pending |
| Phase 5 | US3 (P3) - Intelligent Confirmations | 5 | 2 | Pending |
| Phase 6 | Polish & Cross-Cutting | 4 | 3 | Pending |
| **Total** | | **28** | **17** | |

---

## Dependencies

### User Story Completion Order

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational)
    ↓
Phase 3 (US1 - P1) ← MVP - Must complete first
    ↓
Phase 4 (US2 - P2) ← Depends on US1
    ↓
Phase 5 (US3 - P3) ← Depends on US1 and US2
    ↓
Phase 6 (Polish)
```

### Story Dependencies

- **US1 (P1)**: No dependencies (can start after Foundational)
- **US2 (P2)**: Depends on US1 (needs basic agent functionality)
- **US3 (P3)**: Depends on US1 and US2 (needs conversation context)

---

## Phase 1: Setup

**Goal**: Initialize project structure and verify prerequisites

**Duration**: 30 minutes

### Tasks

- [x] T001 Verify OpenAI API key is configured in backend/.env
- [x] T002 [P] Create prompts directory at backend/app/prompts/
- [x] T003 [P] Create test fixtures directory at backend/tests/fixtures/

**Validation**:
- OpenAI API key present in .env
- Directory structure matches plan.md
- All prerequisites from quickstart.md satisfied

---

## Phase 2: Foundational (Blocking Prerequisites)

**Goal**: Implement core agent infrastructure needed by all user stories

**Duration**: 2-3 hours

**Independent Test**: Agent service can load system prompt and execute tools

### Tasks

- [ ] T004 [P] Create system prompt file at backend/app/prompts/system_prompt.txt with agent personality, tool descriptions, and natural language patterns
- [ ] T005 [P] Create agent service skeleton at backend/app/services/agent_service.py with __init__, _load_system_prompt, check_pending_confirmation, and execute_tool methods
- [ ] T006 [P] Enhance tool registry at backend/app/mcp_tools/registry.py to add metadata fields (requires_confirmation, destructive, examples) to tool schemas
- [ ] T007 Create agent test fixtures at backend/tests/fixtures/agent_fixtures.py with mock OpenAI responses and test conversations

**Validation**:
- System prompt loads successfully (>500 characters)
- Agent service initializes without errors
- Tool registry returns enhanced schemas with metadata
- Test fixtures available for unit tests

---

## Phase 3: User Story 1 (P1) - Natural Language Task Management

**Goal**: Enable users to manage tasks through natural language (create, list, update, delete, complete)

**Priority**: P1 (Must Have) - MVP

**Independent Test**: User can say "Add a task to buy groceries" and task is created in database

**Acceptance Criteria**:
1. User can create tasks via natural language
2. User can list tasks via natural language
3. User can complete tasks via natural language
4. User can update tasks via natural language
5. User can delete tasks via natural language (without confirmation for now)

### Tasks

- [x] T008 [P] [US1] Implement agent_service._load_system_prompt() method in backend/app/services/agent_service.py to read from prompts/system_prompt.txt with error handling
- [x] T009 [P] [US1] Implement agent_service.execute_tool() method in backend/app/services/agent_service.py to route tool calls to task_tools (create_task, list_tasks, update_task, delete_task, complete_task)
- [x] T010 [P] [US1] Create unit tests at backend/tests/unit/test_agent_service.py for system prompt loading, tool execution routing, and error handling
- [x] T011 [US1] Integrate agent service into chat router at backend/app/routers/chat.py by importing agent_service and using execute_tool for function calls
- [x] T012 [P] [US1] Create integration test at backend/tests/integration/test_agent_flow.py for "Add a task" flow (user message → create_task called → task in database)
- [x] T013 [P] [US1] Create integration test at backend/tests/integration/test_agent_flow.py for "List tasks" flow (user message → list_tasks called → tasks formatted in response)
- [x] T014 [P] [US1] Create integration test at backend/tests/integration/test_agent_flow.py for "Complete task" flow (user message → complete_task called → task.completed = true)
- [x] T015 [US1] Test end-to-end natural language task management via POST /api/{user_id}/chat with real database and verify all 5 operations work

**Validation**:
- All 5 task operations work via natural language
- Integration tests pass (create, list, complete)
- Tasks persist in database correctly
- Natural language responses are clear and helpful
- User isolation enforced (can only access own tasks)

**Parallel Execution**:
- T008, T009, T010 can run in parallel (different methods/files)
- T012, T013, T014 can run in parallel (different test scenarios)

---

## Phase 4: User Story 2 (P2) - Contextual Conversation

**Goal**: Enable multi-turn conversations with context continuity

**Priority**: P2 (Should Have)

**Independent Test**: User creates task, then says "Actually, change the title" and agent references previous task

**Acceptance Criteria**:
1. Agent maintains context across multiple turns
2. User can reference previous messages ("the task I just created")
3. Agent provides context-aware responses
4. Conversation state persists in database

**Dependencies**: Requires US1 (basic agent functionality)

### Tasks

- [x] T016 [P] [US2] Verify conversation context loading in backend/app/routers/chat.py uses message_service.get_conversation_context() with last 50 messages
- [x] T017 [P] [US2] Verify system prompt injection in backend/app/routers/chat.py includes agent_service.system_prompt in OpenAI messages
- [x] T018 [US2] Create integration test at backend/tests/integration/test_agent_flow.py for multi-turn context flow (create task → update same task by reference)
- [x] T019 [US2] Test conversation continuity across server restarts by stopping server, restarting, and continuing conversation with same conversation_id

**Validation**:
- Agent references previous messages correctly
- Context maintained across 5+ message turns
- Conversation persists after server restart
- Token usage stays within limits (<1000 per turn)

**Parallel Execution**:
- T016, T017 can run in parallel (different verification tasks)

---

## Phase 5: User Story 3 (P3) - Intelligent Confirmations

**Goal**: Request user confirmation for destructive operations

**Priority**: P3 (Nice to Have)

**Independent Test**: User says "Delete all my tasks", agent asks for confirmation, user confirms, tasks deleted

**Acceptance Criteria**:
1. Agent asks for confirmation before deleting tasks
2. User can confirm with "yes", "confirm", "do it"
3. User can cancel with "no", "cancel", "nevermind"
4. Pending action stored in database during confirmation

**Dependencies**: Requires US1 (basic agent functionality) and US2 (conversation context)

### Tasks

- [x] T020 [P] [US3] Implement agent_service.check_pending_confirmation() method in backend/app/services/agent_service.py to query messages table for pending confirmations
- [x] T021 [P] [US3] Add confirmation checking logic to backend/app/routers/chat.py before OpenAI call to detect pending confirmations and handle user responses
- [x] T022 [US3] Update tool registry at backend/app/mcp_tools/registry.py to mark delete_task with requires_confirmation=true in metadata
- [x] T023 [US3] Create integration test at backend/tests/integration/test_agent_flow.py for delete with confirmation flow (request delete → confirmation asked → user confirms → task deleted)
- [x] T024 [US3] Create integration test at backend/tests/integration/test_agent_flow.py for cancel confirmation flow (request delete → confirmation asked → user cancels → task not deleted)

**Validation**:
- Confirmation requested for delete operations
- Pending state stored in messages.tool_calls
- User can confirm or cancel
- Confirmation state cleared after resolution
- Timeout handling works (5 minutes)

**Parallel Execution**:
- T020, T021 can run in parallel (different components)

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Finalize implementation with error handling, documentation, and optimization

**Duration**: 1-2 days

### Tasks

- [x] T025 [P] Add comprehensive error handling to backend/app/services/agent_service.py for OpenAI API failures, tool execution errors, and invalid user input
- [x] T026 [P] Add logging statements to backend/app/services/agent_service.py for agent requests, tool executions, token usage, and errors
- [x] T027 [P] Create user documentation at docs/agent-user-guide.md with natural language examples, common patterns, and troubleshooting
- [x] T028 Run all tests (unit + integration) and verify >80% code coverage for agent_service.py

**Validation**:
- All error scenarios handled gracefully
- Comprehensive logging in place
- Documentation complete and accurate
- Test coverage >80%
- All acceptance criteria met

**Parallel Execution**:
- T025, T026, T027 can run in parallel (different concerns)

---

## Testing Strategy

### Unit Tests (backend/tests/unit/test_agent_service.py)

**Coverage**:
- System prompt loading (success and failure cases)
- Tool execution routing (all 5 tools)
- Confirmation state tracking
- Error handling (OpenAI errors, tool errors)

**Mocking**:
- Mock OpenAI API responses
- Mock database queries
- Mock tool execution results

### Integration Tests (backend/tests/integration/test_agent_flow.py)

**Scenarios**:
1. Create task flow (T012)
2. List tasks flow (T013)
3. Complete task flow (T014)
4. Multi-turn context flow (T018)
5. Delete with confirmation flow (T023)
6. Cancel confirmation flow (T024)

**Database**: Use real PostgreSQL test database

**OpenAI**: Mock responses for predictable testing

### End-to-End Tests (Optional)

**With Real OpenAI API** (expensive, run sparingly):
- Natural language understanding accuracy
- Intent recognition for various phrasings
- Tool call correctness
- Response quality

---

## Parallel Execution Examples

### Phase 2 (Foundational) - All Parallel
```bash
# Terminal 1
task T004  # Create system prompt

# Terminal 2
task T005  # Create agent service skeleton

# Terminal 3
task T006  # Enhance tool registry

# Terminal 4
task T007  # Create test fixtures
```

### Phase 3 (US1) - Parallel Groups

**Group 1: Core Implementation**
```bash
# Terminal 1
task T008  # Implement _load_system_prompt

# Terminal 2
task T009  # Implement execute_tool

# Terminal 3
task T010  # Create unit tests
```

**Group 2: Integration Tests**
```bash
# Terminal 1
task T012  # Test create task flow

# Terminal 2
task T013  # Test list tasks flow

# Terminal 3
task T014  # Test complete task flow
```

### Phase 6 (Polish) - All Parallel
```bash
# Terminal 1
task T025  # Add error handling

# Terminal 2
task T026  # Add logging

# Terminal 3
task T027  # Create documentation
```

---

## MVP Scope (Recommended First Iteration)

**Minimum Viable Product**: User Story 1 (P1) only

**Tasks**: T001-T015 (15 tasks)

**Duration**: 2-3 days

**Deliverable**: Users can manage tasks via natural language (create, list, update, delete, complete)

**Validation**:
- All 5 task operations work via natural language
- Integration tests pass
- Tasks persist in database
- User isolation enforced

**Why This is MVP**:
- Delivers core value proposition (natural language task management)
- Independently testable and deployable
- No dependencies on other user stories
- Can gather user feedback before building P2/P3 features

---

## Implementation Notes

### File Paths Reference

**New Files**:
- `backend/app/services/agent_service.py` - Agent orchestration logic
- `backend/app/prompts/system_prompt.txt` - Agent personality and guidelines
- `backend/tests/unit/test_agent_service.py` - Unit tests
- `backend/tests/integration/test_agent_flow.py` - Integration tests
- `backend/tests/fixtures/agent_fixtures.py` - Test fixtures
- `docs/agent-user-guide.md` - User documentation

**Modified Files**:
- `backend/app/routers/chat.py` - Add agent integration and confirmation logic
- `backend/app/mcp_tools/registry.py` - Add metadata to tool schemas

**Reused Files** (no changes):
- `backend/app/services/ai_service.py` - OpenAI API wrapper
- `backend/app/services/conversation_service.py` - Conversation management
- `backend/app/services/message_service.py` - Message persistence
- `backend/app/mcp_tools/task_tools.py` - Tool implementations
- `backend/app/models/conversation.py` - Conversation model
- `backend/app/models/message.py` - Message model

### Key Implementation Details

**System Prompt Structure** (T004):
```
You are a helpful task management assistant...

Available Tools:
- create_task: Use when user wants to add/create a new task
- list_tasks: Use when user wants to see/show/list their tasks
...

Guidelines:
1. Always confirm before deleting tasks
2. Ask clarifying questions when intent is ambiguous
3. Never hallucinate task data
```

**Agent Service Methods** (T005, T008, T009):
```python
class AgentService:
    def __init__(self):
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self) -> str:
        # Load from prompts/system_prompt.txt

    async def check_pending_confirmation(
        self, session, conversation_id
    ) -> Optional[Dict]:
        # Query messages for pending confirmations

    async def execute_tool(
        self, session, user_id, function_name, function_args
    ) -> Dict:
        # Route to appropriate tool
```

**Tool Registry Metadata** (T006):
```python
{
    "type": "function",
    "function": {
        "name": "delete_task",
        "description": "...",
        "parameters": {...},
        "metadata": {
            "requires_confirmation": true,
            "destructive": true,
            "examples": ["Delete the task", "Remove my task"]
        }
    }
}
```

**Confirmation Flow Logic** (T021):
```python
# Before OpenAI call
pending = await agent_service.check_pending_confirmation(session, conversation_id)
if pending and user_message in ["yes", "confirm", "do it"]:
    # Execute pending tool
    result = await execute_tool(...)
    # Clear pending state
elif pending and user_message in ["no", "cancel", "nevermind"]:
    # Clear pending state, confirm cancellation
```

---

## Success Criteria

### Functional Requirements
- [x] Natural language task creation (US1)
- [x] Natural language task listing (US1)
- [x] Natural language task completion (US1)
- [x] Natural language task updates (US1)
- [x] Natural language task deletion (US1)
- [x] Multi-turn conversation support (US2)
- [x] Context continuity across turns (US2)
- [x] Confirmation flows for destructive operations (US3)
- [x] Graceful error handling (Polish)
- [x] User isolation enforcement (All phases)

### Performance Requirements
- Response time <3s (P50), <5s (P95)
- Tool execution <500ms
- Token usage <1000 per turn
- 99.5% uptime
- Support 100+ concurrent conversations

### Quality Requirements
- Intent recognition accuracy ≥95%
- Parameter extraction accuracy ≥90%
- Tool call success rate ≥98%
- Error recovery rate ≥95%
- User satisfaction ≥4.0/5.0
- Test coverage >80%

---

## Risk Mitigation

### During Implementation

**Risk**: OpenAI API costs exceed budget
**Mitigation**: Monitor token usage in T026, set spending limits

**Risk**: Intent misclassification
**Mitigation**: Comprehensive system prompt in T004, test with various phrasings in T012-T014

**Risk**: Confirmation flow complexity
**Mitigation**: Simple state machine in T020-T021, comprehensive testing in T023-T024

---

## Next Steps After Task Completion

1. **Deploy to Staging**: Test with internal users
2. **Monitor Metrics**: Token usage, response time, error rate
3. **Gather Feedback**: User satisfaction, common patterns
4. **Optimize**: Improve system prompt based on feedback
5. **Production Rollout**: Gradual rollout with feature flag

---

## Task Execution Commands

### Start Implementation
```bash
# Run tasks in order
cd backend
python -m pytest tests/unit/test_agent_service.py  # After T010
python -m pytest tests/integration/test_agent_flow.py  # After T012-T014
```

### Verify Completion
```bash
# Check all tasks complete
grep -c "\- \[x\]" specs/005-openai-agents-sdk/tasks.md

# Run all tests
python -m pytest tests/ -v --cov=app/services/agent_service.py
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
- `- [ ] T001 Verify OpenAI API key is configured in backend/.env`
- `- [ ] T005 [P] Create agent service skeleton at backend/app/services/agent_service.py`
- `- [ ] T012 [P] [US1] Create integration test at backend/tests/integration/test_agent_flow.py`

---

**Status**: Ready for implementation
**Next Command**: `/sp.implement` to execute tasks automatically
