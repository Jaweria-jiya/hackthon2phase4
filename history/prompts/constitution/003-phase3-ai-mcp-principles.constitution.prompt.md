---
id: PHR-003
title: Phase III AI/MCP Principles Addition
stage: constitution
date: 2026-02-05
surface: cli
model: claude-sonnet-4-5
feature: N/A
branch: N/A
user: ALI
command: /sp.constitution
labels: [constitution, phase3, ai-agent, mcp-tools, backward-compatibility]
links:
  spec: N/A
  ticket: N/A
  adr: N/A
  pr: N/A
files:
  - path: .specify/memory/constitution.md
    action: updated
    lines_changed: 149
  - path: .specify/templates/spec-template.md
    action: updated
    lines_changed: 35
  - path: .specify/templates/plan-template.md
    action: updated
    lines_changed: 8
  - path: .specify/templates/tasks-template.md
    action: updated
    lines_changed: 25
tests: []
---

## Prompt

```
/sp.constitution

Project: AI-Native Todo Chatbot (Phase III Extension)

Core principles:
- Backward compatibility with Phase II
- Stateless server architecture
- Deterministic MCP tool execution
- Secure authentication via Better Auth
- Clear separation between AI reasoning and data mutation

Key standards:
- No Phase II API removal
- All AI actions must go through MCP tools
- No in-memory conversation state
- All chat context persisted in Neon DB
- JWT validated on every request
- Tool outputs must be structured JSON

Constraints:
- Database: Neon PostgreSQL + SQLModel
- Backend: FastAPI + OpenAI Agents SDK
- MCP: Official MCP SDK only
- Frontend: OpenAI ChatKit UI
- Authentication: Better Auth
- Chat API: POST /api/{user_id}/chat

Success criteria:
- Users can manage todos using natural language
- Conversations survive server restarts
- MCP tools handle all task mutations
- AI always confirms actions
- Errors handled gracefully
- Phase II functionality remains fully operational
```

## Response snapshot

Updated constitution from v1.1.0 to v1.2.0 with five new Phase III principles:

**Principle XIII: Backward Compatibility Guarantee**
- Phase II REST API must remain fully operational
- Dual interface (traditional UI + chat)
- Shared database, independent deployment

**Principle XIV: Stateless AI Agent Architecture**
- No in-memory conversation state
- Database-only persistence
- Restart resilience, horizontal scaling

**Principle XV: MCP Tool Determinism & Safety**
- Official MCP SDK only
- Structured JSON outputs
- Idempotent, validated tools
- No direct database access

**Principle XVI: AI-Data Mutation Separation**
- Tool-mediated mutations only
- Tools call Phase II endpoints
- Authorization preserved
- Audit trail for AI actions

**Principle XVII: Conversation State Persistence**
- Conversations and messages tables
- Proper indexing for performance
- Context window management
- User isolation enforced

Also added:
- AI/MCP Technology Stack section
- AI/MCP Standards section (tool schemas, execution flow, error handling)
- Chat message UI patterns
- Updated endpoint security matrix
- Phase III testing requirements

## Outcome

- ✅ Impact: Constitution updated to v1.2.0 with comprehensive Phase III AI/MCP principles
- 🧪 Tests: N/A (documentation update)
- 📁 Files: 4 files updated (constitution + 3 templates)
- 🔁 Next prompts: Create Phase III feature spec using `/sp.specify`, then `/sp.plan` for implementation planning
- 🧠 Reflection: Successfully extended constitution while preserving all Phase II principles. Templates now include AI/MCP validation steps.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test template updates by running `/sp.specify` for a Phase III feature
