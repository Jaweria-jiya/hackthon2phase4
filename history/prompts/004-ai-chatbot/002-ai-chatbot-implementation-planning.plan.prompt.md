---
id: PHR-002
title: AI Chatbot Implementation Planning
stage: plan
date: 2026-02-05
surface: cli
model: claude-sonnet-4-5
feature: 004-ai-chatbot
branch: 004-ai-chatbot
user: ALI
command: /sp.plan
labels: [plan, phase3, ai-chatbot, architecture, mcp-tools, chatkit, stateless]
links:
  spec: specs/004-ai-chatbot/spec.md
  ticket: N/A
  adr: N/A
  pr: N/A
files:
  - path: specs/004-ai-chatbot/plan.md
    action: created
    lines_changed: 414
  - path: specs/004-ai-chatbot/research.md
    action: created
    lines_changed: 250
  - path: specs/004-ai-chatbot/data-model.md
    action: created
    lines_changed: 380
  - path: specs/004-ai-chatbot/contracts/chat-api.yaml
    action: created
    lines_changed: 280
  - path: specs/004-ai-chatbot/contracts/mcp-tools.json
    action: created
    lines_changed: 320
  - path: specs/004-ai-chatbot/quickstart.md
    action: created
    lines_changed: 350
  - path: CLAUDE.md
    action: updated
    lines_changed: 2
tests: []
---

## Prompt

```
/sp.plan

Phase III Spec 1 — Chat UI Layer

Focus areas:
- Chat routing architecture in Next.js App Router
- ChatKit component hierarchy
- API client wrapper with JWT injection
- Conversation ID persistence strategy
- MCP tool implementation
- Stateless server architecture
- Integration testing strategy
```

## Response snapshot

Generated comprehensive implementation plan for Phase III AI Chatbot with complete architecture decisions and supporting documentation.

**Plan.md** (414 lines):
- Technical context: TypeScript/Python, Next.js/FastAPI, ChatKit/OpenAI Agents SDK
- Constitution check: All Phase II and Phase III principles satisfied
- Project structure: Web app with additive changes (no Phase II modifications)
- 5 key architectural decisions documented with rationale
- Database schema: 2 new tables (conversations, messages)
- API contracts: 3 new endpoints with full specs
- MCP tools: 6 tools defined with JSON schemas
- Integration testing strategy: 5 test scenarios
- Technical flow diagrams for frontend and backend

**Research.md** (250 lines):
- 5 research areas fully investigated
- ChatKit integration pattern with Server/Client Component boundaries
- JWT extraction and injection strategy
- Conversation ID persistence (URL param + localStorage)
- MCP tool architecture (thin wrappers around Phase II endpoints)
- Stateless server design with database-backed context
- Performance targets and risk mitigations

**Data-model.md** (380 lines):
- Entity relationship diagram
- 2 new tables: conversations (5 columns), messages (7 columns)
- Composite indexes for performance
- SQLModel definitions with relationships
- Query patterns for common operations
- Migration scripts (SQL)
- Validation rules and security considerations

**Contracts/chat-api.yaml** (280 lines):
- OpenAPI 3.0.3 specification
- 3 endpoints: POST /chat, GET /conversations, GET /messages
- Full request/response schemas
- Error responses (401, 403, 404, 422, 500)
- JWT Bearer authentication

**Contracts/mcp-tools.json** (320 lines):
- 6 MCP tools with JSON schemas
- Input/output schemas for each tool
- Idempotency specifications
- Error handling patterns
- Implementation notes (auth, authorization, error propagation)

**Quickstart.md** (350 lines):
- Prerequisites and dependencies
- Environment setup (frontend + backend)
- Database migration instructions
- Development workflow (start servers, access chat)
- 6 manual testing scenarios
- Automated testing commands
- Troubleshooting guide (5 common issues)
- Performance monitoring metrics
- Development tips and common commands

## Outcome

- ✅ Impact: Complete Phase III implementation plan with 6 artifacts generated
- 🧪 Tests: Testing strategy defined (manual + automated)
- 📁 Files: 6 files created (plan, research, data-model, 2 contracts, quickstart) + 1 updated (CLAUDE.md)
- 🔁 Next prompts: Run `/sp.tasks` to generate implementation tasks organized by user story
- 🧠 Reflection: Plan successfully addresses all constitution principles (XIII-XVII). Architecture decisions documented with clear rationale. Backward compatibility preserved.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution check - PASSED (all gates satisfied)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Generate tasks and begin implementation with Phase 1 (database schema)
