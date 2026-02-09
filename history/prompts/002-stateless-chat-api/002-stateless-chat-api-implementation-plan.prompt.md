---
id: 002-stateless-chat-api-002
title: stateless-chat-api-implementation-plan
stage: plan
date: 2026-02-06
surface: cli
model: claude-sonnet-4-5
feature: 002-stateless-chat-api
branch: 002-stateless-chat-api
user: ALI
command: /sp.plan
labels: [planning, architecture, chat-api, openai-integration, mcp-tools]
links:
  spec: specs/002-stateless-chat-api/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - path: specs/002-stateless-chat-api/plan.md
    action: created
    lines: 350
  - path: specs/002-stateless-chat-api/research.md
    action: created
    lines: 380
  - path: specs/002-stateless-chat-api/data-model.md
    action: created
    lines: 450
  - path: specs/002-stateless-chat-api/contracts/chat-api.openapi.yaml
    action: created
    lines: 520
  - path: specs/002-stateless-chat-api/quickstart.md
    action: created
    lines: 480
tests: []
---

## Prompt

```
/sp.plan Phase III Spec 2 — Stateless Chat Backend

Create:

Chat API flow

Persistence service layout

JWT validation logic

Decisions:

When to create new conversation

Message ordering strategy

Error propagation rules

Integration Agent Tasks:

Ensure chat API uses same auth as Phase II APIs

Validate DB sessions shared safely

Testing Strategy:

Send first message

Restart server

Continue conversation

Verify DB persistence

Technical Flow:

Build chat_router

Implement conversation_service

Add message_repo

Attach JWT middleware
```

## Response snapshot

Created comprehensive implementation plan for stateless chat API with database persistence:

**Planning Phases Completed**:

**Phase 0 - Research (6 decisions documented)**:
1. MCP Tool Integration Scope: Implement 5 tools (create_task, list_tasks, get_task, complete_task, delete_task) - required by spec, core value proposition
2. OpenAI API Integration: Chat Completions API with stateless reconstruction, tiktoken for token management, tenacity for retry logic
3. Context Window Strategy: Sliding window with last 50 messages, truncate from oldest first, fits within GPT-4-turbo limits
4. Database Schema: Two-table design (conversations + messages) with composite indexes for optimal query performance
5. JWT Middleware: Reuse existing Phase II middleware without modification - verified compatibility
6. Error Handling: Retry with exponential backoff for transient failures, structured error responses

**Phase 1 - Design (4 artifacts generated)**:
1. Data Model (`data-model.md`): Complete entity definitions with relationships, validation rules, indexes, query patterns, and performance considerations
2. API Contracts (`contracts/chat-api.openapi.yaml`): OpenAPI 3.0 specification with 4 endpoints, request/response schemas, error responses, and examples
3. Quickstart Guide (`quickstart.md`): Developer onboarding with environment setup, database migration, testing procedures, and troubleshooting
4. Agent Context Update: Updated CLAUDE.md with new technologies (OpenAI SDK, tiktoken, tenacity)

**Key Architectural Decisions**:
- Stateless architecture: Rebuild context from PostgreSQL on every request (no in-memory state)
- JWT authentication: Reuse Phase II middleware for consistency and security
- MCP tools: Call existing Phase II REST endpoints (no direct database access)
- Token management: Intelligent truncation with tiktoken to prevent context overflow
- Message ordering: Sequence numbers (not timestamps) for reliable chronological ordering
- Error handling: Save user message before AI call (ensures no message loss)

**Database Schema**:
- `conversations` table: id, user_id, title, model, system_prompt, total_tokens, timestamps
- `messages` table: id, conversation_id, role, content, sequence, token_count, timestamps
- Indexes: (user_id, updated_at), (conversation_id, sequence) for optimal query performance
- Constraints: Foreign keys with CASCADE, unique (conversation_id, sequence), check constraints

**API Endpoints**:
- POST /api/{user_id}/chat - Send message and receive AI response
- GET /api/{user_id}/conversations - List user's conversations
- GET /api/{user_id}/conversations/{id} - Get conversation with messages
- DELETE /api/{user_id}/conversations/{id} - Delete conversation

**Constitution Compliance**:
- ✅ Phase II: JWT auth, user isolation, security standards
- ✅ Phase III: Backward compatibility, stateless architecture, conversation persistence, user isolation
- ⚠️ MCP tools: Scope clarified in research, implementation in tasks phase

## Outcome

- ✅ Impact: Created production-ready implementation plan with complete research, data model, API contracts, and developer quickstart guide
- 🧪 Tests: No tests created (planning phase)
- 📁 Files: 5 files created (plan.md: 350 lines, research.md: 380 lines, data-model.md: 450 lines, chat-api.openapi.yaml: 520 lines, quickstart.md: 480 lines)
- 🔁 Next prompts: `/sp.tasks` to generate implementation tasks with dependencies and test cases
- 🧠 Reflection: Planning complete with all technical decisions documented. Research phase resolved all NEEDS CLARIFICATION items through parallel agent tasks. Design phase generated comprehensive artifacts ready for implementation. MCP tool integration scope confirmed - 5 tools required for task manipulation via natural language. Ready to proceed to task generation.

## Evaluation notes (flywheel)

- Failure modes observed: None - planning completed successfully with parallel research agents
- Graders run and results (PASS/FAIL): Constitution check - ALL PASS (Phase II and Phase III compliance verified)
- Prompt variant (if applicable): Standard /sp.plan workflow with Phase 0 research and Phase 1 design
- Next experiment (smallest change to try): Proceed to /sp.tasks to validate plan completeness through task decomposition and test case generation
