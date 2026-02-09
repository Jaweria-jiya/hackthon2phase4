"""
End-to-end test script for natural language task management.

This script tests all 5 task operations through the chat API:
1. Create task
2. List tasks
3. Get task
4. Complete task
5. Delete task

Run this script with a real database and OpenAI API key to verify
the complete agent reasoning layer works end-to-end.

Usage:
    python -m pytest tests/e2e/test_agent_e2e.py -v -s

Requirements:
    - Real PostgreSQL database running
    - Valid OpenAI API key in .env
    - Backend server running (or use TestClient)
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4
import asyncio

from app.main import app
from app.models.task import Task
from sqlmodel import select


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_e2e_create_task_natural_language(
    async_client: AsyncClient,
    test_user_id: str,
    test_token: str,
    async_session
):
    """
    E2E Test 1: Create task via natural language.

    User says: "Add a task to buy groceries tomorrow"
    Expected: Task created in database with title and scheduled_date
    """
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={"message": "Add a task to buy groceries tomorrow"},
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify response structure
    assert "conversation_id" in data
    assert "assistant_message" in data

    # Verify task was created in database
    result = await async_session.exec(
        select(Task).where(Task.user_id == test_user_id).where(Task.title.contains("groceries"))
    )
    task = result.first()

    assert task is not None
    assert "groceries" in task.title.lower()
    print(f"✓ Task created: {task.title} (ID: {task.id})")

    return data["conversation_id"], str(task.id)


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_e2e_list_tasks_natural_language(
    async_client: AsyncClient,
    test_user_id: str,
    test_token: str,
    async_session
):
    """
    E2E Test 2: List tasks via natural language.

    User says: "Show me my tasks"
    Expected: AI returns formatted list of all user's tasks
    """
    # Create some test tasks first
    task1 = Task(user_id=test_user_id, title="Buy groceries", completed=False)
    task2 = Task(user_id=test_user_id, title="Finish project", completed=False)
    task3 = Task(user_id=test_user_id, title="Call dentist", completed=True)

    async_session.add_all([task1, task2, task3])
    await async_session.commit()

    # Request task list via natural language
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={"message": "Show me my tasks"},
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify response contains task information
    assistant_content = data["assistant_message"]["content"].lower()
    assert "groceries" in assistant_content or "task" in assistant_content

    print(f"✓ Tasks listed successfully")
    print(f"  Assistant response: {data['assistant_message']['content'][:100]}...")


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_e2e_get_task_natural_language(
    async_client: AsyncClient,
    test_user_id: str,
    test_token: str,
    async_session
):
    """
    E2E Test 3: Get specific task via natural language.

    User says: "Tell me about the groceries task"
    Expected: AI retrieves and describes the specific task
    """
    # Create a test task
    task = Task(
        user_id=test_user_id,
        title="Buy groceries",
        description="milk, eggs, bread",
        completed=False
    )
    async_session.add(task)
    await async_session.commit()
    await async_session.refresh(task)

    # Request task details via natural language
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={"message": "Tell me about the groceries task"},
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify response contains task details
    assistant_content = data["assistant_message"]["content"].lower()
    assert "groceries" in assistant_content

    print(f"✓ Task details retrieved successfully")
    print(f"  Assistant response: {data['assistant_message']['content'][:100]}...")


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_e2e_complete_task_natural_language(
    async_client: AsyncClient,
    test_user_id: str,
    test_token: str,
    async_session
):
    """
    E2E Test 4: Complete task via natural language.

    User says: "Mark the groceries task as done"
    Expected: Task.completed set to True in database
    """
    # Create a test task
    task = Task(
        user_id=test_user_id,
        title="Buy groceries",
        completed=False
    )
    async_session.add(task)
    await async_session.commit()
    await async_session.refresh(task)
    task_id = task.id

    # Complete task via natural language
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={"message": "Mark the groceries task as done"},
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify task was marked as completed in database
    await async_session.refresh(task)
    assert task.completed is True

    print(f"✓ Task completed successfully: {task.title}")


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_e2e_delete_task_natural_language(
    async_client: AsyncClient,
    test_user_id: str,
    test_token: str,
    async_session
):
    """
    E2E Test 5: Delete task via natural language.

    User says: "Delete the groceries task"
    Expected: Task removed from database

    Note: In Phase 3 (US1), delete works without confirmation.
    Confirmation flow is added in Phase 5 (US3).
    """
    # Create a test task
    task = Task(
        user_id=test_user_id,
        title="Buy groceries",
        completed=False
    )
    async_session.add(task)
    await async_session.commit()
    await async_session.refresh(task)
    task_id = task.id

    # Delete task via natural language
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={"message": "Delete the groceries task"},
        headers={"Authorization": f"Bearer {test_token}"}
    )

    assert response.status_code == 200
    data = response.json()

    # Verify task was deleted from database
    result = await async_session.exec(
        select(Task).where(Task.id == task_id)
    )
    deleted_task = result.first()

    assert deleted_task is None

    print(f"✓ Task deleted successfully")


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_e2e_full_workflow(
    async_client: AsyncClient,
    test_user_id: str,
    test_token: str,
    async_session
):
    """
    E2E Test 6: Complete workflow testing all operations in sequence.

    This test simulates a real user session:
    1. Create a task
    2. List tasks to see it
    3. Complete the task
    4. List tasks again to verify completion
    5. Delete the task
    6. List tasks to verify deletion
    """
    print("\n" + "="*60)
    print("E2E FULL WORKFLOW TEST")
    print("="*60)

    # Step 1: Create task
    print("\n1. Creating task...")
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={"message": "Add a task to buy milk"},
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    conversation_id = response.json()["conversation_id"]
    print(f"   ✓ Task created (conversation: {conversation_id})")

    # Step 2: List tasks
    print("\n2. Listing tasks...")
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={
            "message": "Show me my tasks",
            "conversation_id": conversation_id
        },
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    content = response.json()["assistant_message"]["content"]
    assert "milk" in content.lower()
    print(f"   ✓ Tasks listed: {content[:80]}...")

    # Step 3: Complete task
    print("\n3. Completing task...")
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={
            "message": "Mark the milk task as done",
            "conversation_id": conversation_id
        },
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    print(f"   ✓ Task marked as completed")

    # Step 4: Verify completion
    print("\n4. Verifying completion...")
    result = await async_session.exec(
        select(Task).where(Task.user_id == test_user_id).where(Task.title.contains("milk"))
    )
    task = result.first()
    assert task is not None
    assert task.completed is True
    print(f"   ✓ Task completion verified in database")

    # Step 5: Delete task
    print("\n5. Deleting task...")
    response = await async_client.post(
        f"/api/{test_user_id}/chat",
        json={
            "message": "Delete the milk task",
            "conversation_id": conversation_id
        },
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    print(f"   ✓ Task deleted")

    # Step 6: Verify deletion
    print("\n6. Verifying deletion...")
    result = await async_session.exec(
        select(Task).where(Task.id == task.id)
    )
    deleted_task = result.first()
    assert deleted_task is None
    print(f"   ✓ Task deletion verified in database")

    print("\n" + "="*60)
    print("✓ FULL WORKFLOW TEST PASSED")
    print("="*60 + "\n")


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║  E2E Test Suite: Natural Language Task Management            ║
    ║  Phase 3 (US1) - MVP Validation                              ║
    ╚══════════════════════════════════════════════════════════════╝

    This test suite validates all 5 task operations work through
    natural language conversation with the AI agent.

    Prerequisites:
    ✓ PostgreSQL database running
    ✓ OpenAI API key configured in .env
    ✓ Backend dependencies installed

    Run with:
        python -m pytest tests/e2e/test_agent_e2e.py -v -s --tb=short

    Or run specific test:
        python -m pytest tests/e2e/test_agent_e2e.py::test_e2e_full_workflow -v -s
    """)
