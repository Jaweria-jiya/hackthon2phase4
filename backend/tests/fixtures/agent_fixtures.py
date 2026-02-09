"""Test fixtures for agent service testing."""
from typing import Dict, Any, List
from uuid import UUID, uuid4
from datetime import datetime


# Mock OpenAI responses
MOCK_OPENAI_CREATE_TASK_RESPONSE = {
    "id": "chatcmpl-123",
    "object": "chat.completion",
    "created": 1677652288,
    "model": "gpt-4-turbo-preview",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_abc123",
                        "type": "function",
                        "function": {
                            "name": "create_task",
                            "arguments": '{"title": "buy groceries", "description": "milk, eggs, bread"}'
                        }
                    }
                ]
            },
            "finish_reason": "tool_calls"
        }
    ],
    "usage": {
        "prompt_tokens": 100,
        "completion_tokens": 50,
        "total_tokens": 150
    }
}

MOCK_OPENAI_LIST_TASKS_RESPONSE = {
    "id": "chatcmpl-456",
    "object": "chat.completion",
    "created": 1677652288,
    "model": "gpt-4-turbo-preview",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_def456",
                        "type": "function",
                        "function": {
                            "name": "list_tasks",
                            "arguments": '{}'
                        }
                    }
                ]
            },
            "finish_reason": "tool_calls"
        }
    ],
    "usage": {
        "prompt_tokens": 80,
        "completion_tokens": 30,
        "total_tokens": 110
    }
}

MOCK_OPENAI_COMPLETE_TASK_RESPONSE = {
    "id": "chatcmpl-789",
    "object": "chat.completion",
    "created": 1677652288,
    "model": "gpt-4-turbo-preview",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_ghi789",
                        "type": "function",
                        "function": {
                            "name": "complete_task",
                            "arguments": '{"task_id": "550e8400-e29b-41d4-a716-446655440000"}'
                        }
                    }
                ]
            },
            "finish_reason": "tool_calls"
        }
    ],
    "usage": {
        "prompt_tokens": 90,
        "completion_tokens": 40,
        "total_tokens": 130
    }
}

MOCK_OPENAI_FINAL_RESPONSE = {
    "id": "chatcmpl-final",
    "object": "chat.completion",
    "created": 1677652288,
    "model": "gpt-4-turbo-preview",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "I've created a task for you to buy groceries."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 120,
        "completion_tokens": 20,
        "total_tokens": 140
    }
}

# Mock tool execution results
MOCK_CREATE_TASK_RESULT = {
    "success": True,
    "task": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "buy groceries",
        "description": "milk, eggs, bread",
        "completed": False,
        "scheduled_date": None,
        "created_at": "2026-02-06T12:00:00Z"
    }
}

MOCK_LIST_TASKS_RESULT = {
    "success": True,
    "tasks": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "title": "buy groceries",
            "description": "milk, eggs, bread",
            "completed": False,
            "scheduled_date": None,
            "created_at": "2026-02-06T12:00:00Z"
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440001",
            "title": "finish project",
            "description": "Complete the implementation",
            "completed": False,
            "scheduled_date": "2026-02-10",
            "created_at": "2026-02-06T11:00:00Z"
        }
    ],
    "count": 2
}

MOCK_COMPLETE_TASK_RESULT = {
    "success": True,
    "task": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "buy groceries",
        "completed": True,
        "updated_at": "2026-02-06T12:05:00Z"
    },
    "message": "Task marked as completed"
}

MOCK_DELETE_TASK_RESULT = {
    "success": True,
    "message": "Task 'buy groceries' deleted successfully"
}

# Test conversation data
TEST_USER_ID = UUID("550e8400-e29b-41d4-a716-446655440000")
TEST_CONVERSATION_ID = UUID("7c9e6679-7425-40de-944b-e07fc1f90ae7")
TEST_TASK_ID = UUID("550e8400-e29b-41d4-a716-446655440000")

TEST_CONVERSATION_MESSAGES = [
    {
        "role": "user",
        "content": "Add a task to buy groceries"
    },
    {
        "role": "assistant",
        "content": "I've created a task for you to buy groceries.",
        "tool_calls": [
            {
                "id": "call_abc123",
                "type": "function",
                "function": {
                    "name": "create_task",
                    "arguments": '{"title": "buy groceries"}'
                }
            }
        ]
    },
    {
        "role": "tool",
        "tool_call_id": "call_abc123",
        "content": '{"success": true, "task": {"id": "550e8400-e29b-41d4-a716-446655440000", "title": "buy groceries"}}'
    }
]

# Pending confirmation data
MOCK_PENDING_CONFIRMATION = {
    "pending_confirmation": True,
    "action": "delete_task",
    "tool_call": {
        "id": "call_xyz789",
        "type": "function",
        "function": {
            "name": "delete_task",
            "arguments": '{"task_id": "550e8400-e29b-41d4-a716-446655440000"}'
        }
    },
    "expires_at": "2026-02-06T12:35:00Z"
}


def get_mock_openai_response(tool_name: str) -> Dict[str, Any]:
    """
    Get mock OpenAI response for a specific tool.

    Args:
        tool_name: Name of the tool

    Returns:
        Mock OpenAI API response
    """
    responses = {
        "create_task": MOCK_OPENAI_CREATE_TASK_RESPONSE,
        "list_tasks": MOCK_OPENAI_LIST_TASKS_RESPONSE,
        "complete_task": MOCK_OPENAI_COMPLETE_TASK_RESPONSE,
    }
    return responses.get(tool_name, MOCK_OPENAI_FINAL_RESPONSE)


def get_mock_tool_result(tool_name: str) -> Dict[str, Any]:
    """
    Get mock tool execution result.

    Args:
        tool_name: Name of the tool

    Returns:
        Mock tool execution result
    """
    results = {
        "create_task": MOCK_CREATE_TASK_RESULT,
        "list_tasks": MOCK_LIST_TASKS_RESULT,
        "complete_task": MOCK_COMPLETE_TASK_RESULT,
        "delete_task": MOCK_DELETE_TASK_RESULT,
    }
    return results.get(tool_name, {"success": False, "error": "Unknown tool"})
