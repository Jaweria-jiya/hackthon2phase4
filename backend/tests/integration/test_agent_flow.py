"""Integration tests for agent conversation flows."""
import pytest
from unittest.mock import patch, AsyncMock
from uuid import uuid4
from httpx import AsyncClient
from sqlmodel import select

from app.main import app
from app.models.task import Task
from app.models.conversation import Conversation
from app.models.message import Message
from tests.fixtures.agent_fixtures import (
    MOCK_OPENAI_CREATE_TASK_RESPONSE,
    MOCK_OPENAI_LIST_TASKS_RESPONSE,
    MOCK_OPENAI_COMPLETE_TASK_RESPONSE,
    MOCK_OPENAI_FINAL_RESPONSE,
)


@pytest.mark.asyncio
async def test_create_task_flow(async_client: AsyncClient, test_user_id: str, test_token: str, async_session):
    """
    Test complete flow for creating a task via natural language.

    Flow:
    1. User sends message: "Add a task to buy groceries"
    2. OpenAI API called with system prompt and user message
    3. OpenAI responds with create_task tool call
    4. Tool executed, task created in database
    5. OpenAI called again with tool result
    6. Final response returned to user
    """
    # Mock OpenAI API responses
    mock_responses = [
        MOCK_OPENAI_CREATE_TASK_RESPONSE,  # First call: AI decides to call create_task
        MOCK_OPENAI_FINAL_RESPONSE,  # Second call: AI generates final response
    ]

    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        # Configure mock to return responses in sequence
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': None,
                        'tool_calls': [type('obj', (object,), {
                            'id': 'call_abc123',
                            'type': 'function',
                            'function': type('obj', (object,), {
                                'name': 'create_task',
                                'arguments': '{"title": "buy groceries", "description": "milk, eggs, bread"}'
                            })()
                        })()]
                    })()
                })()],
                'usage': type('obj', (object,), {
                    'total_tokens': 150,
                    'prompt_tokens': 100,
                    'completion_tokens': 50
                })()
            })()),
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': "I've created a task for you to buy groceries."
                    })(),
                    'finish_reason': 'stop'
                })()],
                'usage': type('obj', (object,), {
                    'total_tokens': 140,
                    'prompt_tokens': 120,
                    'completion_tokens': 20
                })()
            })())
        ]

        # Send chat message
        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={"message": "Add a task to buy groceries"},
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert "conversation_id" in data
        assert "user_message" in data
        assert "assistant_message" in data
        assert data["user_message"]["content"] == "Add a task to buy groceries"
        assert "created a task" in data["assistant_message"]["content"].lower()

        # Verify task was created in database
        conversation_id = data["conversation_id"]
        result = await async_session.exec(
            select(Task).where(Task.user_id == test_user_id)
        )
        tasks = result.all()

        assert len(tasks) == 1
        assert tasks[0].title == "buy groceries"
        assert tasks[0].description == "milk, eggs, bread"
        assert tasks[0].completed is False

        # Verify OpenAI was called twice (tool call + final response)
        assert mock_openai.call_count == 2


@pytest.mark.asyncio
async def test_list_tasks_flow(async_client: AsyncClient, test_user_id: str, test_token: str, async_session):
    """
    Test complete flow for listing tasks via natural language.

    Flow:
    1. Create some test tasks in database
    2. User sends message: "Show me my tasks"
    3. OpenAI API called with system prompt and user message
    4. OpenAI responds with list_tasks tool call
    5. Tool executed, tasks retrieved from database
    6. OpenAI called again with tool result
    7. Final response with formatted task list returned to user
    """
    # Create test tasks
    from app.models.task import Task
    task1 = Task(
        user_id=test_user_id,
        title="buy groceries",
        description="milk, eggs, bread",
        completed=False
    )
    task2 = Task(
        user_id=test_user_id,
        title="finish project",
        description="Complete the implementation",
        completed=False,
        scheduled_date="2026-02-10"
    )
    async_session.add(task1)
    async_session.add(task2)
    await async_session.commit()

    # Mock OpenAI API responses
    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': None,
                        'tool_calls': [type('obj', (object,), {
                            'id': 'call_def456',
                            'type': 'function',
                            'function': type('obj', (object,), {
                                'name': 'list_tasks',
                                'arguments': '{}'
                            })()
                        })()]
                    })()
                })()],
                'usage': type('obj', (object,), {
                    'total_tokens': 110,
                    'prompt_tokens': 80,
                    'completion_tokens': 30
                })()
            })()),
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': "You have 2 tasks:\n1. buy groceries - milk, eggs, bread\n2. finish project - Complete the implementation (scheduled for 2026-02-10)"
                    })(),
                    'finish_reason': 'stop'
                })()],
                'usage': type('obj', (object,), {
                    'total_tokens': 140,
                    'prompt_tokens': 100,
                    'completion_tokens': 40
                })()
            })())
        ]

        # Send chat message
        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={"message": "Show me my tasks"},
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert "conversation_id" in data
        assert "assistant_message" in data
        assert "2 tasks" in data["assistant_message"]["content"].lower()
        assert "buy groceries" in data["assistant_message"]["content"]
        assert "finish project" in data["assistant_message"]["content"]

        # Verify OpenAI was called twice
        assert mock_openai.call_count == 2


@pytest.mark.asyncio
async def test_complete_task_flow(async_client: AsyncClient, test_user_id: str, test_token: str, async_session):
    """
    Test complete flow for completing a task via natural language.

    Flow:
    1. Create a test task in database
    2. User sends message: "Mark the groceries task as done"
    3. OpenAI API called with system prompt and user message
    4. OpenAI responds with complete_task tool call
    5. Tool executed, task.completed set to True in database
    6. OpenAI called again with tool result
    7. Final response confirming completion returned to user
    """
    # Create test task
    from app.models.task import Task
    task = Task(
        user_id=test_user_id,
        title="buy groceries",
        description="milk, eggs, bread",
        completed=False
    )
    async_session.add(task)
    await async_session.commit()
    await async_session.refresh(task)
    task_id = str(task.id)

    # Mock OpenAI API responses
    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': None,
                        'tool_calls': [type('obj', (object,), {
                            'id': 'call_ghi789',
                            'type': 'function',
                            'function': type('obj', (object,), {
                                'name': 'complete_task',
                                'arguments': f'{{"task_id": "{task_id}"}}'
                            })()
                        })()]
                    })()
                })()],
                'usage': type('obj', (object,), {
                    'total_tokens': 130,
                    'prompt_tokens': 90,
                    'completion_tokens': 40
                })()
            })()),
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': "I've marked the 'buy groceries' task as completed."
                    })(),
                    'finish_reason': 'stop'
                })()],
                'usage': type('obj', (object,), {
                    'total_tokens': 140,
                    'prompt_tokens': 120,
                    'completion_tokens': 20
                })()
            })())
        ]

        # Send chat message
        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={"message": "Mark the groceries task as done"},
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert "conversation_id" in data
        assert "assistant_message" in data
        assert "completed" in data["assistant_message"]["content"].lower() or "marked" in data["assistant_message"]["content"].lower()

        # Verify task was marked as completed in database
        await async_session.refresh(task)
        assert task.completed is True

        # Verify OpenAI was called twice
        assert mock_openai.call_count == 2


@pytest.mark.asyncio
async def test_multi_turn_context_flow(async_client: AsyncClient, test_user_id: str, test_token: str, async_session):
    """
    Test multi-turn conversation with context continuity.

    Flow:
    1. User creates a task
    2. User references the task in next message ("change the title")
    3. Agent maintains context and updates the correct task
    """
    # First turn: Create task
    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': None,
                        'tool_calls': [type('obj', (object,), {
                            'id': 'call_abc123',
                            'type': 'function',
                            'function': type('obj', (object,), {
                                'name': 'create_task',
                                'arguments': '{"title": "buy groceries"}'
                            })()
                        })()]
                    })()
                })()],
                'usage': type('obj', (object,), {'total_tokens': 150})()
            })()),
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': "I've created a task to buy groceries."
                    })(),
                    'finish_reason': 'stop'
                })()],
                'usage': type('obj', (object,), {'total_tokens': 140})()
            })())
        ]

        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={"message": "Add a task to buy groceries"},
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        conversation_id = response.json()["conversation_id"]

    # Verify task was created
    result = await async_session.exec(
        select(Task).where(Task.user_id == test_user_id)
    )
    tasks = result.all()
    assert len(tasks) == 1
    assert tasks[0].title == "buy groceries"

    # Second turn: Reference previous task (context continuity test)
    # This verifies that conversation context is loaded from database
    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        # Mock should receive context including previous messages
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': "Got it! The task title remains 'buy groceries'."
                    })(),
                    'finish_reason': 'stop'
                })()],
                'usage': type('obj', (object,), {'total_tokens': 160})()
            })())
        ]

        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={
                "message": "Actually, keep the title as is",
                "conversation_id": conversation_id
            },
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify conversation_id is the same
        assert data["conversation_id"] == conversation_id

        # Verify OpenAI received context (check call was made)
        assert mock_openai.call_count == 1

        # Verify the messages parameter included previous context
        call_args = mock_openai.call_args
        messages = call_args.kwargs.get("messages", [])

        # Should have: system prompt + previous user message + previous assistant + current user message
        assert len(messages) >= 4


@pytest.mark.asyncio
async def test_delete_with_confirmation_flow(async_client: AsyncClient, test_user_id: str, test_token: str, async_session):
    """
    Test delete task with confirmation flow.

    Flow:
    1. Create a test task
    2. User requests deletion
    3. Agent asks for confirmation (stores pending state)
    4. User confirms
    5. Task is deleted from database
    """
    # Create test task
    from app.models.task import Task
    task = Task(
        user_id=test_user_id,
        title="buy groceries",
        description="milk, eggs, bread",
        completed=False
    )
    async_session.add(task)
    await async_session.commit()
    await async_session.refresh(task)
    task_id = str(task.id)

    # Step 1: Request deletion (should trigger confirmation)
    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': None,
                        'tool_calls': [type('obj', (object,), {
                            'id': 'call_delete123',
                            'type': 'function',
                            'function': type('obj', (object,), {
                                'name': 'delete_task',
                                'arguments': f'{{"task_id": "{task_id}"}}'
                            })()
                        })()]
                    })()
                })()],
                'usage': type('obj', (object,), {'total_tokens': 150})()
            })())
        ]

        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={"message": "Delete the groceries task"},
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        data = response.json()
        conversation_id = data["conversation_id"]

        # Verify confirmation was requested
        assert "sure" in data["assistant_message"]["content"].lower() or "confirm" in data["assistant_message"]["content"].lower()

        # Verify task still exists
        await async_session.refresh(task)
        assert task is not None

    # Step 2: User confirms deletion
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={
            "message": "yes",
            "conversation_id": conversation_id
        },
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify confirmation response
    assert "done" in data["assistant_message"]["content"].lower() or "deleted" in data["assistant_message"]["content"].lower()

    # Verify task was deleted from database
    result = await async_session.exec(
        select(Task).where(Task.id == task_id)
    )
    deleted_task = result.first()
    assert deleted_task is None


@pytest.mark.asyncio
async def test_cancel_confirmation_flow(async_client: AsyncClient, test_user_id: str, test_token: str, async_session):
    """
    Test cancel confirmation flow.

    Flow:
    1. Create a test task
    2. User requests deletion
    3. Agent asks for confirmation (stores pending state)
    4. User cancels
    5. Task remains in database
    """
    # Create test task
    from app.models.task import Task
    task = Task(
        user_id=test_user_id,
        title="buy groceries",
        description="milk, eggs, bread",
        completed=False
    )
    async_session.add(task)
    await async_session.commit()
    await async_session.refresh(task)
    task_id = str(task.id)

    # Step 1: Request deletion (should trigger confirmation)
    with patch("app.services.ai_service.openai_service.client.chat.completions.create") as mock_openai:
        mock_openai.side_effect = [
            AsyncMock(return_value=type('obj', (object,), {
                'choices': [type('obj', (object,), {
                    'message': type('obj', (object,), {
                        'role': 'assistant',
                        'content': None,
                        'tool_calls': [type('obj', (object,), {
                            'id': 'call_delete456',
                            'type': 'function',
                            'function': type('obj', (object,), {
                                'name': 'delete_task',
                                'arguments': f'{{"task_id": "{task_id}"}}'
                            })()
                        })()]
                    })()
                })()],
                'usage': type('obj', (object,), {'total_tokens': 150})()
            })())
        ]

        response = await async_client.post(
            f"/api/{test_user_id}/chat",
            json={"message": "Delete the groceries task"},
            headers={"Authorization": f"Bearer {test_token}"}
        )

        assert response.status_code == 200
        data = response.json()
        conversation_id = data["conversation_id"]

        # Verify confirmation was requested
        assert "sure" in data["assistant_message"]["content"].lower() or "confirm" in data["assistant_message"]["content"].lower()

    # Step 2: User cancels deletion
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={
            "message": "no",
            "conversation_id": conversation_id
        },
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify cancellation response
    assert "cancel" in data["assistant_message"]["content"].lower() or "okay" in data["assistant_message"]["content"].lower()

    # Verify task still exists in database
    await async_session.refresh(task)
    assert task is not None
    assert task.title == "buy groceries"

