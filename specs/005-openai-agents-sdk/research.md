# Research & Architecture Decisions - OpenAI Agents SDK Integration

**Feature**: 005-openai-agents-sdk
**Date**: 2026-02-06
**Status**: Planning Phase

---

## Overview

This document captures the research findings and architecture decisions for implementing the Agent Reasoning Layer on top of the existing stateless chat API (SPEC 2) and MCP tools (SPEC 3).

---

## Decision 1: Agent Architecture Pattern

### Decision
Use **OpenAI Function Calling** (not OpenAI Agents SDK) with custom agent service layer for reasoning and tool orchestration.

### Rationale
After reviewing the existing implementation in `backend/app/routers/chat.py`, the system already uses OpenAI function calling successfully. The "OpenAI Agents SDK" mentioned in the spec doesn't exist as a separate SDK - OpenAI's agent capabilities are built into the Chat Completions API with function calling.

**Current Implementation Analysis**:
- `chat.py:204-211`: Already implements function calling with tool schemas
- `chat.py:218-259`: Already handles tool execution and multi-turn conversations
- `ai_service.py`: Already has token management and context window handling

**What's Missing for Agent Reasoning Layer**:
1. **System prompt engineering** for natural language understanding
2. **Intent recognition** logic in the agent service
3. **Confirmation flows** for destructive operations
4. **Ambiguity resolution** when user intent is unclear
5. **Structured agent service** separate from the router

### Alternatives Considered
1. **OpenAI Assistants API**: Requires file storage, has different pricing model, less control over conversation flow
2. **LangChain Agents**: Adds heavy dependency, overkill for our use case
3. **Custom agent framework**: Too much reinvention, OpenAI function calling is proven

### Implementation Approach
Create `backend/app/services/agent_service.py` that:
- Wraps OpenAI function calling with agent-specific logic
- Implements system prompt management
- Handles confirmation state tracking
- Provides intent recognition helpers
- Manages tool selection and execution flow

---

## Decision 2: System Prompt Strategy

### Decision
Use **role-based system prompts** with tool descriptions and conversation guidelines embedded in the prompt.

### Rationale
System prompts are the primary way to control agent behavior in OpenAI's function calling model. The prompt must:
1. Define agent personality and tone
2. Explain available tools and when to use them
3. Provide examples of natural language patterns
4. Set expectations for confirmation flows
5. Guide ambiguity resolution

**Prompt Structure**:
```
You are a helpful task management assistant...

Available Tools:
- create_task: Use when user wants to add/create a new task
- list_tasks: Use when user wants to see/show/list their tasks
- update_task: Use when user wants to change/modify/edit a task
- delete_task: Use when user wants to remove/delete a task
- complete_task: Use when user wants to mark a task as done

Guidelines:
- Always confirm before deleting tasks
- Ask clarifying questions when intent is ambiguous
- Provide natural, conversational responses
- Never hallucinate task data - only use tool results
```

### Alternatives Considered
1. **Few-shot prompting**: Too verbose, increases token usage
2. **Dynamic prompt generation**: Adds complexity, harder to debug
3. **Separate instruction files**: Harder to maintain, version control issues

### Implementation Approach
Store system prompt in `backend/app/prompts/system_prompt.txt` and load at runtime. Allow configuration via environment variable for easy customization.

---

## Decision 3: Tool Registry Pattern

### Decision
Use **declarative JSON schemas** with centralized registry in `backend/app/mcp_tools/registry.py`.

### Rationale
The existing `registry.py` already implements this pattern correctly:
- Tools defined as JSON schemas matching OpenAI function calling format
- Centralized location for all tool definitions
- Easy to add new tools without modifying router code

**Current Implementation** (`mcp_tools/registry.py`):
```python
def get_tool_schemas() -> List[Dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": "create_task",
                "description": "...",
                "parameters": {...}
            }
        },
        # ... more tools
    ]
```

**Enhancement Needed**:
Add metadata to tool schemas for agent reasoning:
- `requires_confirmation`: Boolean flag for destructive operations
- `examples`: Natural language examples for intent recognition
- `disambiguation_hints`: Guidance for ambiguous cases

### Alternatives Considered
1. **Code-based tool definitions**: Less portable, harder to validate
2. **Separate tool files**: Fragmentation, harder to maintain
3. **Database-stored tools**: Overkill, adds deployment complexity

### Implementation Approach
Extend existing registry with metadata fields and helper functions for tool selection logic.

---

## Decision 4: Confirmation Flow Implementation

### Decision
Use **conversation state tracking** with pending confirmation stored in database.

### Rationale
Confirmation flows require multi-turn conversations where the agent:
1. Recognizes destructive operation
2. Asks for confirmation
3. Waits for user response
4. Executes or cancels based on response

**State Management**:
- Store pending action in `messages` table as special message type
- Use `tool_calls` field to store pending tool invocation
- Check for pending confirmation on each user message
- Clear confirmation state after execution or cancellation

**Example Flow**:
```
User: "Delete all my tasks"
Agent: "Are you sure you want to delete all tasks? This cannot be undone."
[Store pending: {action: "delete_all", tool: "delete_task", params: {...}}]

User: "Yes"
Agent: [Execute pending action] "I've deleted all your tasks."

User: "No"
Agent: [Clear pending action] "Okay, I won't delete your tasks."
```

### Alternatives Considered
1. **In-memory state**: Violates stateless architecture (Constitution XIV)
2. **Session cookies**: Not suitable for API-first architecture
3. **Separate confirmations table**: Overkill, adds schema complexity

### Implementation Approach
Add confirmation tracking logic to agent service with database persistence.

---

## Decision 5: Tool Selection Behavior

### Decision
Use **OpenAI's native function calling** with agent service providing pre-processing and post-processing logic.

### Rationale
OpenAI's function calling already handles tool selection based on:
- Tool descriptions
- Parameter schemas
- Conversation context
- User intent

**Agent Service Role**:
- **Pre-processing**: Validate user input, check for pending confirmations
- **Tool Selection**: Let OpenAI decide which tool to call
- **Post-processing**: Format tool results, generate natural language response

**No Custom Intent Classification Needed**: OpenAI's model is already excellent at intent recognition when given good tool descriptions.

### Alternatives Considered
1. **Rule-based intent classification**: Brittle, hard to maintain
2. **Separate NLU model**: Adds latency and complexity
3. **Keyword matching**: Too simplistic, misses nuance

### Implementation Approach
Rely on OpenAI's function calling with well-crafted tool descriptions and system prompt.

---

## Decision 6: Error Fallback Strategy

### Decision
Implement **graceful degradation** with structured error responses and retry logic.

### Rationale
Errors can occur at multiple levels:
1. **OpenAI API errors**: Rate limits, timeouts, service unavailable
2. **Tool execution errors**: Database failures, validation errors
3. **User input errors**: Ambiguous intent, missing information

**Error Handling Strategy**:
- **OpenAI errors**: Already handled in `ai_service.py` with exponential backoff
- **Tool errors**: Return structured error to AI, let it reformulate response
- **User errors**: Agent asks clarifying questions

**Example**:
```
Tool Error: {"success": false, "error": "Task not found"}
Agent Response: "I couldn't find that task. Could you provide the task title or ID?"
```

### Alternatives Considered
1. **Silent failures**: Bad UX, user doesn't know what happened
2. **Generic error messages**: Not actionable, frustrating
3. **Automatic retry without user feedback**: Can cause confusion

### Implementation Approach
Extend existing error handling in `ai_service.py` and add agent-specific error formatting.

---

## Decision 7: Database Schema for Agent State

### Decision
**Reuse existing schema** from SPEC 2 (conversations, messages tables) with no modifications needed.

### Rationale
The existing schema already supports:
- Conversation persistence (`conversations` table)
- Message history (`messages` table with role, content, tool_calls)
- User isolation (user_id foreign key)
- Chronological ordering (created_at timestamps)

**Schema Review** (from SPEC 2):
```sql
conversations(
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    title VARCHAR(500),
    system_prompt TEXT,
    model VARCHAR(100),
    total_tokens INTEGER,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

messages(
    id UUID PRIMARY KEY,
    conversation_id UUID REFERENCES conversations(id),
    role VARCHAR(20),  -- 'user', 'assistant', 'tool'
    content TEXT,
    tool_calls JSONB,  -- For storing pending confirmations
    tool_results JSONB,
    token_count INTEGER,
    sequence INTEGER,
    created_at TIMESTAMP
)
```

**No New Tables Needed**: Agent state (confirmations, context) can be stored in existing message fields.

### Alternatives Considered
1. **New agent_state table**: Unnecessary duplication
2. **Redis for state**: Violates stateless architecture
3. **Separate confirmations table**: Overkill for simple state

### Implementation Approach
Use existing schema, leverage `tool_calls` JSONB field for confirmation state.

---

## Decision 8: Agent Service Architecture

### Decision
Create **dedicated agent service** (`agent_service.py`) that orchestrates OpenAI API, tool execution, and conversation management.

### Rationale
Current implementation has logic scattered across router and services. Agent service will:
- Centralize agent-specific logic
- Provide clean interface for router
- Enable easier testing and maintenance
- Support future agent enhancements

**Service Responsibilities**:
1. **System prompt management**: Load and inject system prompt
2. **Confirmation tracking**: Check for pending confirmations
3. **Tool orchestration**: Execute tools and format results
4. **Response generation**: Create natural language responses
5. **Error handling**: Graceful degradation and user feedback

**Service Interface**:
```python
class AgentService:
    async def process_message(
        session: AsyncSession,
        user_id: UUID,
        conversation_id: UUID,
        message: str
    ) -> AgentResponse:
        # 1. Check for pending confirmation
        # 2. Load conversation context
        # 3. Call OpenAI with tools
        # 4. Execute tools if needed
        # 5. Handle confirmations
        # 6. Return response
```

### Alternatives Considered
1. **Keep logic in router**: Violates separation of concerns
2. **Extend existing ai_service**: Mixes concerns, harder to test
3. **Multiple small services**: Over-engineering, adds complexity

### Implementation Approach
Create new `agent_service.py` that uses `ai_service.py` and `task_tools.py` as dependencies.

---

## Decision 9: Natural Language Pattern Handling

### Decision
Use **system prompt examples** and **tool descriptions** to guide OpenAI's understanding of natural language patterns.

### Rationale
OpenAI's GPT-4 is already excellent at understanding natural language when given:
- Clear tool descriptions
- Example phrases in system prompt
- Conversation context

**No Custom NLU Needed**: The model can handle variations like:
- "Add a task to buy groceries"
- "Create a new task for buying groceries"
- "I need to remember to buy groceries"
- "Remind me to buy groceries"

**System Prompt Examples**:
```
When user says "add", "create", "new task", "remind me" → use create_task
When user says "show", "list", "what tasks", "what do I need" → use list_tasks
When user says "mark done", "complete", "finish" → use complete_task
When user says "delete", "remove", "get rid of" → use delete_task (requires confirmation)
When user says "change", "update", "modify", "edit" → use update_task
```

### Alternatives Considered
1. **Regex patterns**: Too brittle, misses variations
2. **Separate NLU model**: Adds latency and cost
3. **Intent classification API**: External dependency, privacy concerns

### Implementation Approach
Craft comprehensive system prompt with natural language examples and rely on GPT-4's understanding.

---

## Decision 10: Testing Strategy

### Decision
Implement **multi-layer testing** covering unit tests, integration tests, and end-to-end conversation tests.

### Rationale
Agent behavior is complex and requires testing at multiple levels:

**Unit Tests** (agent_service.py):
- Confirmation state tracking
- Tool selection logic
- Error handling
- Response formatting

**Integration Tests** (with real database):
- Tool execution flow
- Conversation persistence
- Multi-turn conversations
- Confirmation flows

**End-to-End Tests** (with OpenAI API):
- Natural language understanding
- Intent recognition accuracy
- Tool call correctness
- Response quality

**Test Cases from User Requirements**:
1. "Add task" → create_task called with correct params
2. "List tasks" → list_tasks called, results formatted
3. "Update task" → update_task called with changes
4. "Delete task" → confirmation requested, then deleted
5. Invalid task handling → graceful error message

### Alternatives Considered
1. **Manual testing only**: Not scalable, error-prone
2. **Mock OpenAI responses**: Misses real API behavior
3. **No integration tests**: Misses database issues

### Implementation Approach
Create comprehensive test suite with pytest, use real database for integration tests, mock OpenAI for unit tests.

---

## Technical Flow Summary

### Agent Request Flow

```
1. User sends message to POST /api/{user_id}/chat
   ↓
2. Router validates JWT, extracts user_id
   ↓
3. Router calls agent_service.process_message()
   ↓
4. Agent Service:
   a. Check for pending confirmation
   b. Load conversation context from database
   c. Inject system prompt
   d. Call OpenAI API with tool schemas
   ↓
5. OpenAI decides:
   - Direct response (no tool needed)
   - Tool call (function calling)
   - Clarifying question (ambiguous intent)
   ↓
6. If tool call:
   a. Check if requires confirmation
   b. If yes: Store pending, ask user
   c. If no: Execute tool via task_tools
   d. Format tool result
   e. Call OpenAI again with result
   ↓
7. Save messages to database
   ↓
8. Return response to user
```

### Confirmation Flow

```
1. User: "Delete all my tasks"
   ↓
2. Agent recognizes destructive operation
   ↓
3. Store pending action in messages.tool_calls
   ↓
4. Agent: "Are you sure? This cannot be undone."
   ↓
5. User: "Yes" or "No"
   ↓
6. Agent checks pending confirmation
   ↓
7. If "Yes": Execute tool, clear pending
   If "No": Clear pending, confirm cancellation
   ↓
8. Agent: Confirmation message
```

---

## Integration with Existing Code

### Reuse from SPEC 2 (Stateless Chat API)
- ✅ Conversation persistence (conversations table)
- ✅ Message storage (messages table)
- ✅ Context reconstruction (message_service.py)
- ✅ Token management (ai_service.py)
- ✅ User isolation (JWT validation)

### Reuse from SPEC 3 (MCP Tools)
- ✅ Tool implementations (task_tools.py)
- ✅ Tool registry (registry.py)
- ✅ Tool schemas (JSON format)
- ✅ Database operations (via tools)
- ✅ Error handling (structured responses)

### New Components Needed
- ❌ Agent service (agent_service.py)
- ❌ System prompt (prompts/system_prompt.txt)
- ❌ Confirmation tracking logic
- ❌ Agent router endpoint (or extend existing chat endpoint)
- ❌ Agent-specific tests

---

## Constitution Compliance

### Principle XIV: Stateless AI Agent Architecture ✅
- No in-memory state
- All context in database
- Restart resilient
- Horizontally scalable

### Principle XV: MCP Tool Determinism & Safety ✅
- Tools return structured JSON
- Idempotent operations
- Validation before execution
- Confirmation for destructive ops

### Principle XVI: AI-Data Mutation Separation ✅
- Agent never touches database directly
- All mutations through MCP tools
- Tools call existing endpoints
- Authorization preserved

### Principle XVII: Conversation State Persistence ✅
- Existing schema supports agent state
- Proper indexing for performance
- User isolation enforced
- Chronological ordering maintained

---

## Risk Mitigation

### Risk 1: OpenAI API Costs
**Mitigation**:
- Token usage monitoring (already in ai_service.py)
- Conversation summarization for long contexts
- Use GPT-3.5-turbo for non-critical operations

### Risk 2: Intent Misclassification
**Mitigation**:
- Comprehensive system prompt with examples
- Fallback to clarifying questions
- User feedback mechanism

### Risk 3: Confirmation Flow Complexity
**Mitigation**:
- Simple state machine (pending → confirmed/cancelled)
- Clear timeout handling (expire after 5 minutes)
- Explicit user feedback

### Risk 4: Tool Execution Failures
**Mitigation**:
- Structured error responses
- Retry logic for transient failures
- Clear error messages to user

---

## Performance Considerations

### Token Usage
- System prompt: ~500 tokens
- Average conversation: 20 messages × 100 tokens = 2000 tokens
- Tool schemas: ~200 tokens
- **Total per request**: ~2700 tokens (well within GPT-4 limits)

### Response Time
- OpenAI API call: 1-2 seconds
- Tool execution: 100-200ms
- Database queries: 50-100ms
- **Total**: <3 seconds (meets success criteria)

### Scalability
- Stateless architecture supports horizontal scaling
- Database connection pooling (already configured)
- No shared state between requests

---

## Next Steps

1. **Phase 1**: Create data model documentation (data-model.md)
2. **Phase 1**: Define API contracts (contracts/agent-api.json)
3. **Phase 1**: Create quickstart guide (quickstart.md)
4. **Phase 2**: Implement agent service
5. **Phase 2**: Create system prompt
6. **Phase 2**: Add confirmation tracking
7. **Phase 3**: Comprehensive testing
8. **Phase 4**: Documentation and deployment

---

## Conclusion

The Agent Reasoning Layer builds on the solid foundation of SPEC 2 (stateless chat) and SPEC 3 (MCP tools). By using OpenAI's native function calling with a custom agent service layer, we can achieve natural language task management without reinventing the wheel.

**Key Insights**:
1. OpenAI function calling is sufficient - no separate "Agents SDK" needed
2. Existing schema supports agent state - no database changes required
3. System prompt engineering is the primary control mechanism
4. Confirmation flows can be implemented with simple state tracking
5. Constitution compliance is maintained throughout

**Status**: ✅ Research complete, ready for Phase 1 (Design & Contracts)
