# Agent User Guide

## Natural Language Task Management

Welcome to the AI-powered task management system! This guide will help you understand how to interact with your personal AI assistant to manage your tasks using natural language.

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Basic Operations](#basic-operations)
3. [Natural Language Patterns](#natural-language-patterns)
4. [Advanced Features](#advanced-features)
5. [Confirmation Flows](#confirmation-flows)
6. [Multi-Turn Conversations](#multi-turn-conversations)
7. [Tips & Best Practices](#tips--best-practices)
8. [Troubleshooting](#troubleshooting)

---

## Getting Started

### What is the AI Agent?

The AI agent is your personal task management assistant that understands natural language. Instead of clicking buttons or filling forms, you can simply tell the agent what you want to do in plain English.

### How to Use

Send messages to the chat endpoint:

```bash
POST /api/{user_id}/chat
Authorization: Bearer {your_jwt_token}
Content-Type: application/json

{
  "message": "Add a task to buy groceries tomorrow",
  "conversation_id": "optional-for-continuing-conversation"
}
```

The agent will understand your intent and perform the appropriate action.

---

## Basic Operations

### 1. Creating Tasks

**What you can say:**
- "Add a task to buy groceries"
- "Create a task to call the dentist tomorrow"
- "Remind me to finish the project report"
- "I need to buy milk and eggs"

**Examples:**

```json
// Simple task
{
  "message": "Add a task to buy groceries"
}

// Task with description
{
  "message": "Create a task to buy groceries. I need milk, eggs, and bread"
}

// Task with scheduled date
{
  "message": "Remind me to call the dentist on February 15th"
}
```

**Response:**
```json
{
  "conversation_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "assistant_message": {
    "content": "I've created a task for you to buy groceries."
  }
}
```

---

### 2. Listing Tasks

**What you can say:**
- "Show me my tasks"
- "What do I need to do?"
- "List all my tasks"
- "What's on my todo list?"

**Examples:**

```json
// List all tasks
{
  "message": "Show me my tasks"
}

// List incomplete tasks
{
  "message": "What tasks do I still need to do?"
}

// List completed tasks
{
  "message": "Show me what I've completed"
}
```

**Response:**
```json
{
  "assistant_message": {
    "content": "You have 3 tasks:\n1. Buy groceries - milk, eggs, bread\n2. Call dentist (scheduled for 2026-02-15)\n3. Finish project report"
  }
}
```

---

### 3. Completing Tasks

**What you can say:**
- "Mark the groceries task as done"
- "I finished buying groceries"
- "Complete the dentist task"
- "Check off the project report"

**Examples:**

```json
{
  "message": "Mark the groceries task as done"
}
```

**Response:**
```json
{
  "assistant_message": {
    "content": "Great! I've marked the 'buy groceries' task as completed."
  }
}
```

---

### 4. Updating Tasks

**What you can say:**
- "Change the groceries task title to buy snacks"
- "Update the dentist task to next week"
- "Modify the project deadline"

**Examples:**

```json
{
  "message": "Change the groceries task to buy snacks instead"
}
```

---

### 5. Deleting Tasks

**What you can say:**
- "Delete the groceries task"
- "Remove the dentist appointment"
- "Get rid of the project task"

**Important:** Delete operations require confirmation (see [Confirmation Flows](#confirmation-flows)).

**Examples:**

```json
// Step 1: Request deletion
{
  "message": "Delete the groceries task"
}

// Agent asks for confirmation
{
  "assistant_message": {
    "content": "Are you sure you want to do this? This action cannot be undone."
  }
}

// Step 2: Confirm
{
  "message": "yes",
  "conversation_id": "same-conversation-id"
}

// Task deleted
{
  "assistant_message": {
    "content": "Done! Task 'buy groceries' deleted successfully."
  }
}
```

---

## Natural Language Patterns

The agent understands various ways of expressing the same intent:

### Creating Tasks
- "Add a task to..."
- "Create a task for..."
- "Remind me to..."
- "I need to..."
- "Don't let me forget to..."

### Listing Tasks
- "Show me my tasks"
- "What do I need to do?"
- "List my todos"
- "What's on my list?"
- "What tasks do I have?"

### Completing Tasks
- "Mark [task] as done"
- "I finished [task]"
- "Complete [task]"
- "Check off [task]"
- "[task] is done"

### Updating Tasks
- "Change [task] to..."
- "Update [task]..."
- "Modify [task]..."
- "Edit [task]..."

### Deleting Tasks
- "Delete [task]"
- "Remove [task]"
- "Get rid of [task]"
- "Cancel [task]"

---

## Advanced Features

### Scheduled Tasks

You can specify when a task should be done:

```json
{
  "message": "Remind me to call the dentist on February 15th"
}
```

The agent understands:
- Specific dates: "February 15th", "2026-02-15"
- Relative dates: "tomorrow", "next week", "in 3 days"

### Task Descriptions

Add details to your tasks:

```json
{
  "message": "Add a task to buy groceries. I need milk, eggs, bread, and cheese"
}
```

The agent will extract:
- **Title**: "buy groceries"
- **Description**: "milk, eggs, bread, and cheese"

### Filtering Tasks

Ask for specific subsets:

```json
// Incomplete tasks only
{
  "message": "Show me tasks I haven't finished"
}

// Completed tasks only
{
  "message": "What have I completed?"
}

// Tasks for today
{
  "message": "What do I need to do today?"
}
```

---

## Confirmation Flows

### Why Confirmations?

Destructive operations (like deleting tasks) require confirmation to prevent accidental data loss.

### How It Works

1. **Request**: You ask to delete a task
2. **Confirmation**: Agent asks "Are you sure?"
3. **Response**: You confirm or cancel

### Confirming Actions

To confirm, say:
- "yes"
- "confirm"
- "do it"
- "sure"
- "ok"
- "proceed"

### Canceling Actions

To cancel, say:
- "no"
- "cancel"
- "nevermind"
- "never mind"
- "stop"
- "abort"

### Example Flow

```json
// Step 1: Request deletion
POST /api/{user_id}/chat
{
  "message": "Delete all my tasks"
}

// Response: Confirmation request
{
  "assistant_message": {
    "content": "Are you sure you want to do this? This action cannot be undone."
  }
}

// Step 2: Confirm
POST /api/{user_id}/chat
{
  "message": "yes",
  "conversation_id": "same-id-from-step-1"
}

// Response: Action completed
{
  "assistant_message": {
    "content": "Done! All tasks have been deleted."
  }
}
```

---

## Multi-Turn Conversations

### Context Continuity

The agent remembers your conversation history, allowing natural multi-turn interactions.

### Example: Creating and Updating

```json
// Turn 1: Create task
{
  "message": "Add a task to buy groceries"
}
// Response: "I've created a task for you to buy groceries."

// Turn 2: Reference previous task
{
  "message": "Actually, change the title to buy snacks",
  "conversation_id": "same-id"
}
// Response: "I've updated the task title to 'buy snacks'."

// Turn 3: Complete it
{
  "message": "Mark it as done",
  "conversation_id": "same-id"
}
// Response: "Great! I've marked the 'buy snacks' task as completed."
```

### Tips for Multi-Turn Conversations

1. **Always include conversation_id** to continue a conversation
2. **Use pronouns** like "it", "that task", "the groceries one"
3. **Reference previous context** naturally
4. **The agent remembers** the last 50 messages

---

## Tips & Best Practices

### 1. Be Natural

Don't overthink it! The agent understands natural language:

✅ **Good**: "Add a task to buy groceries tomorrow"
✅ **Also Good**: "Remind me to get milk and eggs tomorrow"
✅ **Still Good**: "I need to buy groceries for the party on Saturday"

### 2. Be Specific

More details help the agent understand your intent:

✅ **Good**: "Add a task to call Dr. Smith about the appointment on February 15th"
❌ **Less Clear**: "Add a task"

### 3. Use Conversation Context

Continue conversations to reference previous tasks:

✅ **Good**: "Change that task to next week"
❌ **Less Clear**: Starting a new conversation each time

### 4. Confirm Destructive Actions

Always read confirmation prompts carefully before confirming deletions.

### 5. Check Your Tasks Regularly

Ask "Show me my tasks" to stay organized.

---

## Troubleshooting

### Agent Doesn't Understand

**Problem**: Agent responds with "I'm not sure what you mean"

**Solutions**:
- Be more specific about what you want
- Use clearer action words (add, delete, show, complete)
- Try rephrasing your request

**Example**:
- ❌ "Groceries"
- ✅ "Add a task to buy groceries"

---

### Wrong Task Modified

**Problem**: Agent modified the wrong task

**Solutions**:
- Be more specific about which task
- Use unique identifiers from the task title
- List tasks first to see exact titles

**Example**:
- ❌ "Complete the task"
- ✅ "Complete the 'buy groceries' task"

---

### Conversation Lost Context

**Problem**: Agent doesn't remember previous messages

**Solutions**:
- Always include `conversation_id` in follow-up messages
- Check that you're using the same conversation_id
- Start a new conversation if needed

---

### Confirmation Not Working

**Problem**: Confirmation doesn't execute the action

**Solutions**:
- Use clear confirmation words: "yes", "confirm", "do it"
- Make sure you're using the same conversation_id
- Check that you're responding to the most recent confirmation request

---

## API Reference

### Endpoint

```
POST /api/{user_id}/chat
```

### Headers

```
Authorization: Bearer {jwt_token}
Content-Type: application/json
```

### Request Body

```json
{
  "message": "Your natural language message",
  "conversation_id": "optional-uuid-for-continuing-conversation"
}
```

### Response

```json
{
  "conversation_id": "uuid",
  "user_message": {
    "id": "uuid",
    "role": "user",
    "content": "Your message",
    "sequence": 1,
    "token_count": 10,
    "created_at": "2026-02-07T12:00:00Z"
  },
  "assistant_message": {
    "id": "uuid",
    "role": "assistant",
    "content": "Agent's response",
    "sequence": 2,
    "token_count": 15,
    "created_at": "2026-02-07T12:00:01Z"
  },
  "tokens_used": 25
}
```

---

## Support

For technical issues or questions:
- Check the [Troubleshooting](#troubleshooting) section
- Review the [Natural Language Patterns](#natural-language-patterns)
- Contact your system administrator

---

## Version

**Agent Version**: 1.0.0
**Last Updated**: February 7, 2026
**Feature**: SPEC 005 - OpenAI Agents SDK Integration
