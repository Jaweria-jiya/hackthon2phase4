"""
Test task creation with a real user from the database.
This will help us verify if the tools work when given a valid user_id.
"""
import asyncio
from uuid import UUID
from app.database import AsyncSessionLocal
from app.mcp_tools.task_tools import task_tools
from sqlmodel import select
from app.models.user import User
from app.models.task import Task

async def test_with_real_user():
    print("=" * 80)
    print("TESTING TASK CREATION WITH REAL USER")
    print("=" * 80)

    async with AsyncSessionLocal() as session:
        # Get first user from database
        result = await session.exec(select(User))
        user = result.first()

        if not user:
            print("ERROR: No users found in database!")
            return

        print(f"\nUsing user: {user.email} (ID: {user.id})")
        print("-" * 80)

        # Test 1: Create a task
        print("\n[TEST 1] Creating task...")
        result = await task_tools.create_task(
            session=session,
            user_id=user.id,
            title="Test Task from Script",
            description="Testing if task creation works with real user",
            scheduled_date="tomorrow"
        )

        print(f"Result: {result}")

        if result.get("success"):
            task_id = result["task"]["id"]
            print(f"✅ Task created successfully! ID: {task_id}")

            # Test 2: List tasks
            print("\n[TEST 2] Listing tasks...")
            list_result = await task_tools.list_tasks(
                session=session,
                user_id=user.id
            )
            print(f"Found {list_result.get('count', 0)} tasks")

            # Test 3: Verify task exists in database
            print("\n[TEST 3] Verifying task in database...")
            task_result = await session.exec(
                select(Task).where(Task.id == UUID(task_id))
            )
            task = task_result.first()

            if task:
                print(f"✅ Task found in database:")
                print(f"   Title: {task.title}")
                print(f"   User ID: {task.user_id}")
                print(f"   Completed: {task.completed}")
            else:
                print(f"❌ Task NOT found in database!")

            # Test 4: Clean up - delete the test task
            print("\n[TEST 4] Cleaning up...")
            delete_result = await task_tools.delete_task(
                session=session,
                user_id=user.id,
                task_id=task_id
            )
            print(f"Delete result: {delete_result}")
        else:
            print(f"❌ Task creation failed: {result.get('error')}")

    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(test_with_real_user())
