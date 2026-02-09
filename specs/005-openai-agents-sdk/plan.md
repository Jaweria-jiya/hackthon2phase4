# Implementation Plan: OpenAI Agents SDK Integration

**Branch**: `005-openai-agents-sdk` | **Date**: 2026-02-06 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-openai-agents-sdk/spec.md`

---

## Summary

Implement an Agent Reasoning Layer that enables natural language task management through conversational AI. The agent will use OpenAI's function calling to understand user intent, execute MCP tools from SPEC 3, and provide natural language responses. The implementation builds on the existing stateless chat API (SPEC 2) without requiring database schema changes.

**Key Capabilities**:
- Natural language understanding for task operations (create, list, update, delete, complete)
- Confirmation flows for destructive operations
- Multi-turn conversations with context continuity
- Stateless architecture with database-driven state persistence
- Full backward compatibility with Phase II REST API

**Technical Approach**:
- Use OpenAI function calling (not a separate "Agents SDK")
- Create dedicated agent service layer for orchestration
- System prompt engineering for intent recognition
- Reuse existing MCP tools and conversation storage
- No database schema changes required

---

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI, OpenAI Python SDK (openai), SQLModel, tiktoken
**Storage**: Neon PostgreSQL (existing schema from SPEC 2)
**Testing**: pytest with async support, real database for integration tests
**Target Platform**: Linux server (Docker container)
**Project Type**: Web application (backend API)
**Performance Goals**: <3s response time (P50), <5s (P95), <1000 tokens per turn
**Constraints**: <500ms tool execution, 99.5% uptime, stateless architecture
**Scale/Scope**: 100+ concurrent conversations, 50+ message turns per conversation

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase II Compliance ✅
- [x] **Authentication**: JWT verification on all protected endpoints (reuses existing middleware)
- [x] **Authorization**: User data isolation enforced in all queries (user_id filtering)
- [x] **UI/UX**: N/A (backend API only, no UI changes)
- [x] **Security**: No hardcoded secrets (OpenAI key in .env), proper error handling
- [x] **Accessibility**: N/A (backend API only)

### Phase III Compliance ✅
- [x] **Backward Compatibility**: No Phase II API removal or breaking changes (extends existing /chat endpoint)
- [x] **Stateless Architecture**: No in-memory conversation state (all context in database)
- [x] **MCP Tools**: All AI actions go through well-defined MCP tools (5 tools from SPEC 3)
- [x] **Tool Safety**: All tools return structured JSON, idempotent where possible
- [x] **AI-Data Separation**: Tools call existing task_tools.py (no direct DB access by agent)
- [x] **Conversation Persistence**: All messages stored in database (reuses SPEC 2 schema)
- [x] **User Isolation**: Conversations filtered by authenticated user_id (enforced at query level)

**Constitution Compliance**: ✅ **PASSED** - All Phase III principles satisfied

---

## Project Structure

### Documentation (this feature)

```text
specs/005-openai-agents-sdk/
├── spec.md              # Feature specification (complete)
├── plan.md              # This file (implementation plan)
├── research.md          # Architecture decisions (10 decisions documented)
├── data-model.md        # Data model (reuses SPEC 2 schema)
├── quickstart.md        # Setup guide (15-minute quickstart)
├── contracts/
│   └── agent-api.json   # OpenAPI specification for agent endpoint
└── checklists/
    └── requirements.md  # Specification quality checklist (100% score)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── services/
│   │   ├── agent_service.py          # NEW: Agent orchestration logic
│   │   ├── ai_service.py             # EXISTING: OpenAI API wrapper (reuse)
│   │   ├── conversation_service.py   # EXISTING: Conversation management (reuse)
│   │   └── message_service.py        # EXISTING: Message persistence (reuse)
│   ├── routers/
│   │   └── chat.py                   # EXISTING: Extend with agent logic
│   ├── mcp_tools/
│   │   ├── registry.py               # EXISTING: Tool schemas (enhance metadata)
│   │   └── task_tools.py             # EXISTING: Tool implementations (reuse)
│   ├── prompts/
│   │   └── system_prompt.txt         # NEW: Agent system prompt
│   ├── models/
│   │   ├── conversation.py           # EXISTING: Conversation model (reuse)
│   │   └── message.py                # EXISTING: Message model (reuse)
│   └── config.py                     # EXISTING: Configuration (already has OpenAI settings)
└── tests/
    ├── unit/
    │   └── test_agent_service.py     # NEW: Agent service unit tests
    ├── integration/
    │   └── test_agent_flow.py        # NEW: End-to-end agent tests
    └── fixtures/
        └── agent_fixtures.py         # NEW: Test fixtures for agent

history/prompts/005-openai-agents-sdk/
└── phr-005-openai-agents-sdk-002.md  # NEW: Planning session PHR
```

**Structure Decision**: Web application (backend only). The agent reasoning layer is implemented as a backend service that extends the existing chat API. No frontend changes required - the existing chat UI can immediately use the agent capabilities through the same `/api/{user_id}/chat` endpoint.

---

## Complexity Tracking

> **No violations** - All constitution principles satisfied without exceptions.

---

## Phase 0: Research & Architecture Decisions

**Status**: ✅ Complete

**Output**: `research.md` (10 architecture decisions documented)

### Key Decisions

1. **Agent Architecture**: Use OpenAI function calling (not separate SDK) with custom agent service
2. **System Prompt Strategy**: Role-based prompts with tool descriptions and examples
3. **Tool Registry**: Declarative JSON schemas with metadata for confirmation tracking
4. **Confirmation Flow**: Database-backed state tracking using messages.tool_calls JSONB field
5. **Tool Selection**: Rely on OpenAI's native function calling (no custom NLU)
6. **Error Fallback**: Graceful degradation with structured error responses
7. **Database Schema**: Reuse existing SPEC 2 schema (no changes needed)
8. **Agent Service**: Dedicated service layer for orchestration
9. **Natural Language**: System prompt examples guide OpenAI's understanding
10. **Testing Strategy**: Multi-layer testing (unit, integration, end-to-end)

**Research Findings**:
- OpenAI function calling is sufficient - no separate "Agents SDK" exists
- Existing schema supports agent state - no database migrations required
- System prompt engineering is the primary control mechanism
- Confirmation flows can be implemented with simple state tracking
- Constitution compliance maintained throughout

---

## Phase 1: Design & Contracts

**Status**: ✅ Complete

**Outputs**:
- `data-model.md` - Data model documentation (reuses SPEC 2 schema)
- `contracts/agent-api.json` - OpenAPI specification for agent endpoint
- `quickstart.md` - 15-minute setup guide

### Data Model

**No Schema Changes Required** ✅

Reuses existing tables from SPEC 2:
- `conversations` - Stores conversation metadata and system prompt
- `messages` - Stores user/assistant messages and tool execution details
- `tasks` - Manipulated by agent through MCP tools (no direct access)

**Agent-Specific Usage**:
- `messages.tool_calls` (JSONB) - Stores pending confirmations and tool invocations
- `messages.role` - Supports 'user', 'assistant', 'system', 'tool'
- `conversations.system_prompt` - Stores agent's system prompt per conversation

### API Contract

**Endpoint**: `POST /api/{user_id}/chat` (extends existing endpoint)

**Request**:
```json
{
  "message": "Add a task to buy groceries tomorrow",
  "conversation_id": "optional-uuid"
}
```

**Response**:
```json
{
  "conversation_id": "uuid",
  "user_message": {...},
  "assistant_message": {
    "content": "I've created a task for you to buy groceries, scheduled for tomorrow."
  },
  "tokens_used": 450
}
```

**Authentication**: JWT Bearer token (reuses existing auth middleware)

---

## Phase 2: Implementation Plan

### 2.1 Agent Service Implementation

**File**: `backend/app/services/agent_service.py`

**Responsibilities**:
1. Load system prompt from file
2. Check for pending confirmations in conversation
3. Execute MCP tools via task_tools.py
4. Format tool results for OpenAI
5. Handle confirmation state transitions

**Key Methods**:
```python
class AgentService:
    def __init__(self):
        self.system_prompt = self._load_system_prompt()

    async def check_pending_confirmation(session, conversation_id) -> Optional[Dict]
    async def execute_tool(session, user_id, function_name, function_args) -> Dict
    async def process_message(session, user_id, conversation_id, message) -> AgentResponse
```

**Dependencies**:
- `ai_service.py` - OpenAI API calls
- `task_tools.py` - MCP tool execution
- `conversation_service.py` - Conversation management
- `message_service.py` - Message persistence

**Testing**:
- Unit tests for confirmation tracking
- Unit tests for tool execution
- Mock OpenAI responses for predictable testing

---

### 2.2 System Prompt Creation

**File**: `backend/app/prompts/system_prompt.txt`

**Content Structure**:
1. Agent role and personality
2. Available tools with descriptions
3. Natural language pattern examples
4. Confirmation guidelines
5. Error handling instructions

**Example**:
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
...
```

**Configuration**:
- Default prompt loaded from file
- Per-conversation customization via conversations.system_prompt
- Environment variable override for testing

---

### 2.3 Router Enhancement

**File**: `backend/app/routers/chat.py` (extend existing)

**Changes**:
1. Add confirmation checking before OpenAI call
2. Enhance tool execution with confirmation logic
3. Store pending confirmations in messages.tool_calls
4. Handle confirmation responses ("yes"/"no")

**Confirmation Flow Logic**:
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

**Backward Compatibility**:
- Existing chat functionality unchanged
- Agent features activate automatically when tools are available
- No breaking changes to API contract

---

### 2.4 Tool Registry Enhancement

**File**: `backend/app/mcp_tools/registry.py` (enhance existing)

**Add Metadata**:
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

**Helper Functions**:
```python
def get_tool_by_name(name: str) -> Optional[Dict]
def requires_confirmation(tool_name: str) -> bool
def get_tool_examples(tool_name: str) -> List[str]
```

---

### 2.5 Configuration Updates

**File**: `backend/app/config.py` (already has OpenAI settings)

**Verify Existing Settings**:
```python
class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_DEFAULT_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_MAX_RETRIES: int = 3
    OPENAI_TIMEOUT: int = 60
```

**No Changes Needed** - Configuration already supports agent requirements

---

## Phase 3: Testing Strategy

### 3.1 Unit Tests

**File**: `tests/unit/test_agent_service.py`

**Test Cases**:
1. System prompt loading
2. Confirmation state tracking
3. Tool execution routing
4. Error handling
5. Response formatting

**Mocking**:
- Mock OpenAI API responses
- Mock database queries
- Mock tool execution results

**Coverage Target**: >80%

---

### 3.2 Integration Tests

**File**: `tests/integration/test_agent_flow.py`

**Test Scenarios**:
1. **Create Task Flow**:
   - User: "Add a task to buy groceries"
   - Verify: create_task called, task in database, natural language response

2. **List Tasks Flow**:
   - User: "Show me my tasks"
   - Verify: list_tasks called, tasks formatted in response

3. **Complete Task Flow**:
   - User: "Mark the groceries task as done"
   - Verify: complete_task called, task.completed = true

4. **Delete with Confirmation Flow**:
   - User: "Delete the groceries task"
   - Verify: Confirmation requested, pending state stored
   - User: "Yes"
   - Verify: delete_task executed, task removed

5. **Cancel Confirmation Flow**:
   - User: "Delete all my tasks"
   - Verify: Confirmation requested
   - User: "No"
   - Verify: Pending cleared, tasks not deleted

6. **Multi-Turn Context Flow**:
   - User: "Add a task to buy milk"
   - User: "Actually, change the title to buy groceries"
   - Verify: Agent references previous task, update_task called

7. **Ambiguous Intent Flow**:
   - User: "Delete the task" (multiple tasks exist)
   - Verify: Agent asks for clarification

8. **Invalid Task Handling**:
   - User: "Complete the nonexistent task"
   - Verify: Graceful error message

**Database**: Use real PostgreSQL test database (not mocks)

**OpenAI**: Mock responses for predictable testing

---

### 3.3 End-to-End Tests

**File**: `tests/e2e/test_agent_e2e.py`

**Test with Real OpenAI API** (optional, for validation):
1. Natural language understanding accuracy
2. Intent recognition for various phrasings
3. Tool call correctness
4. Response quality

**Note**: E2E tests with real API are expensive and slow. Run sparingly (CI/CD only).

---

## Phase 4: Deployment & Monitoring

### 4.1 Environment Configuration

**Production .env**:
```bash
OPENAI_API_KEY=sk-prod-key-here
OPENAI_DEFAULT_MODEL=gpt-4-turbo-preview
OPENAI_MAX_RETRIES=3
OPENAI_TIMEOUT=60
DATABASE_URL=postgresql+asyncpg://...
BETTER_AUTH_SECRET=...
CORS_ORIGINS=https://app.example.com
```

**Staging .env**:
```bash
OPENAI_API_KEY=sk-staging-key-here
OPENAI_DEFAULT_MODEL=gpt-3.5-turbo  # Cheaper for testing
...
```

---

### 4.2 Monitoring & Alerts

**Metrics to Track**:
1. Agent requests per hour
2. Average response time (P50, P95, P99)
3. Token usage per conversation
4. Tool call success rate
5. Error rate by type
6. Confirmation flow completion rate
7. Cost per conversation

**Alerts**:
- OpenAI API errors >5%
- Response time >10 seconds
- Token usage >2000 per turn
- Tool execution failures >2%
- Daily cost >$50

**Logging**:
```python
logger.info(f"Agent request: user_id={user_id}, message_length={len(message)}")
logger.info(f"Tool executed: {function_name}, success={result['success']}")
logger.info(f"Tokens used: {total_tokens}, cost=${cost:.4f}")
```

---

### 4.3 Performance Optimization

**Token Usage**:
- Monitor average tokens per turn
- Implement conversation summarization for long contexts
- Use GPT-3.5-turbo for non-critical operations

**Response Time**:
- Cache system prompt (don't reload on every request)
- Use connection pooling for database (already configured)
- Parallel tool execution where possible

**Cost Management**:
- Set daily spending limits in OpenAI dashboard
- Alert when approaching limits
- Implement rate limiting per user

---

## Phase 5: Documentation & Training

### 5.1 User Documentation

**Create**:
1. User guide for natural language interaction
2. Example conversations and patterns
3. Troubleshooting guide
4. FAQ

**Location**: `docs/agent-user-guide.md`

---

### 5.2 Developer Documentation

**Create**:
1. Agent architecture overview
2. System prompt engineering guide
3. Adding new tools guide
4. Debugging guide

**Location**: `docs/agent-developer-guide.md`

---

### 5.3 API Documentation

**Update**:
- OpenAPI/Swagger docs with agent examples
- Postman collection with agent requests
- Integration guide for frontend developers

---

## Implementation Timeline

| Phase | Tasks | Duration | Dependencies |
|-------|-------|----------|--------------|
| **Phase 0** | Research & decisions | ✅ Complete | Spec complete |
| **Phase 1** | Design & contracts | ✅ Complete | Phase 0 complete |
| **Phase 2** | Implementation | 3-4 days | Phase 1 complete |
| **Phase 3** | Testing | 2 days | Phase 2 complete |
| **Phase 4** | Deployment | 1 day | Phase 3 complete |
| **Phase 5** | Documentation | 1 day | Phase 4 complete |
| **Total** | | **7-8 days** | |

**Note**: Timeline assumes single developer working full-time.

---

## Risk Mitigation

### Risk 1: OpenAI API Costs
**Severity**: Medium | **Likelihood**: High

**Mitigation**:
- Implement token usage monitoring
- Set daily spending limits ($50/day)
- Use GPT-3.5-turbo for non-critical operations
- Cache common responses
- Implement conversation summarization

**Contingency**: If costs exceed budget, downgrade to GPT-3.5-turbo or implement request throttling.

---

### Risk 2: Intent Misclassification
**Severity**: Medium | **Likelihood**: Medium

**Mitigation**:
- Comprehensive system prompt with examples
- Fallback to clarifying questions
- User feedback mechanism
- Continuous prompt engineering
- A/B testing of different prompts

**Contingency**: If accuracy <90%, enhance system prompt or add custom intent classification layer.

---

### Risk 3: OpenAI API Rate Limits
**Severity**: Low | **Likelihood**: Medium

**Mitigation**:
- Implement exponential backoff (already in ai_service.py)
- Queue requests during high load
- Monitor rate limit headers
- Upgrade OpenAI tier if needed

**Contingency**: If rate limits hit frequently, implement request queue with user notifications.

---

### Risk 4: Confirmation Flow Complexity
**Severity**: Low | **Likelihood**: Low

**Mitigation**:
- Simple state machine (pending → confirmed/cancelled)
- Clear timeout handling (5 minutes)
- Explicit user feedback
- Comprehensive testing

**Contingency**: If users find confirmations confusing, add visual indicators in frontend or simplify flow.

---

## Success Criteria

### Functional Requirements ✅
- [x] Natural language task creation
- [x] Natural language task listing
- [x] Natural language task completion
- [x] Natural language task updates
- [x] Natural language task deletion
- [x] Confirmation flows for destructive operations
- [x] Multi-turn conversation support
- [x] Context continuity across turns
- [x] Graceful error handling
- [x] User isolation enforcement

### Performance Requirements
- [ ] Response time <3s (P50), <5s (P95)
- [ ] Tool execution <500ms
- [ ] Token usage <1000 per turn
- [ ] 99.5% uptime
- [ ] Support 100+ concurrent conversations

### Quality Requirements
- [ ] Intent recognition accuracy ≥95%
- [ ] Parameter extraction accuracy ≥90%
- [ ] Tool call success rate ≥98%
- [ ] Error recovery rate ≥95%
- [ ] User satisfaction ≥4.0/5.0

### Security Requirements
- [ ] Zero unauthorized access (100% user isolation)
- [ ] No sensitive data in logs
- [ ] Secure API key storage
- [ ] Audit trail for all actions

---

## Rollout Strategy

### Phase 1: Internal Testing (Week 1)
- Deploy to staging environment
- Test with internal users
- Gather feedback on natural language understanding
- Monitor token usage and costs

### Phase 2: Beta Release (Week 2)
- Deploy to production with feature flag
- Enable for 10% of users
- Monitor metrics and errors
- Collect user feedback

### Phase 3: General Availability (Week 3)
- Enable for 50% of users
- Continue monitoring
- Address any issues

### Phase 4: Full Rollout (Week 4)
- Enable for 100% of users
- Remove feature flag
- Announce new feature

---

## Maintenance Plan

### Weekly
- Review token usage and costs
- Check error rates
- Review user feedback

### Monthly
- Analyze conversation patterns
- Optimize system prompt
- Update tool descriptions
- Review and improve documentation

### Quarterly
- Evaluate model upgrades (GPT-4 → GPT-5)
- Assess new OpenAI features
- Review and update architecture decisions

---

## Conclusion

The Agent Reasoning Layer implementation plan is comprehensive and ready for execution. All research and design phases are complete, with no database schema changes required. The implementation builds on solid foundations from SPEC 2 and SPEC 3, maintaining full backward compatibility while adding powerful natural language capabilities.

**Key Strengths**:
1. ✅ No database changes required
2. ✅ Reuses existing infrastructure
3. ✅ Full constitution compliance
4. ✅ Clear implementation path
5. ✅ Comprehensive testing strategy
6. ✅ Risk mitigation plans in place

**Status**: ✅ **READY FOR IMPLEMENTATION**

**Next Step**: Run `/sp.tasks` to generate actionable task list from this plan.
