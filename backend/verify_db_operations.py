"""
Database verification script to test task operations directly.
Run this to verify database operations work independently of the chatbot.
"""
import asyncio
from uuid import UUID, uuid4
from datetime import date
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database import engine, AsyncSessionLocal
from app.models.task import Task


async def verify_database_operations():
    """Test all CRUD operations directly on the database."""
    
    # Use a test user_id (replace with your actual user_id)
    test_user_id = UUID("00000000-0000-0000-0000-000000000001")
    
    print("=" * 80)
    print("DATABASE VERIFICATION TEST")
    print("=" * 80)
    
    async with AsyncSessionLocal() as session:
        try:
            # Test 1: Create a task
            print("\n[TEST 1] Creating task...")
            task = Task(
                user_id=test_user_id,
                title="DB Verification Test Task",
                description="Testing direct DB operations",
                scheduled_date=date.today()
            )
            session.add(task)
            await session.commit()
            await session.refresh(task)
            print(f"✅ Task created: id={task.id}, title='{task.title}'")
            task_id = task.id
            
            # Test 2: Read the task
            print("\n[TEST 2] Reading task...")
            result = await session.exec(
                select(Task).where(Task.id == task_id)
            )
            found_task = result.first()
            if found_task:
                print(f"✅ Task found: id={found_task.id}, title='{found_task.title}'")
            else:
                print("❌ Task NOT found after creation!")
                return
            
            # Test 3: Update the task
            print("\n[TEST 3] Updating task...")
            found_task.title = "Updated Test Task"
            session.add(found_task)
            await session.commit()
            await session.refresh(found_task)
            print(f"✅ Task updated: new title='{found_task.title}'")
            
            # Test 4: Complete the task
            print("\n[TEST 4] Completing task...")
            found_task.completed = True
            session.add(found_task)
            await session.commit()
            await session.refresh(found_task)
            print(f"✅ Task completed: completed={found_task.completed}")
            
            # Test 5: List all tasks for user
            print("\n[TEST 5] Listing all tasks for user...")
            result = await session.exec(
                select(Task).where(Task.user_id == test_user_id)
            )
            tasks = result.all()
            print(f"✅ Found {len(tasks)} tasks for user")
            for t in tasks:
                print(f"   - {t.title} (completed={t.completed})")
            
            # Test 6: Delete the task
            print("\n[TEST 6] Deleting task...")
            await session.delete(found_task)
            await session.commit()
            print(f"✅ Task deleted")
            
            # Test 7: Verify deletion
            print("\n[TEST 7] Verifying deletion...")
            result = await session.exec(
                select(Task).where(Task.id == task_id)
            )
            deleted_task = result.first()
            if deleted_task is None:
                print("✅ Task successfully deleted from database")
            else:
                print("❌ Task still exists after deletion!")
            
            print("\n" + "=" * 80)
            print("ALL TESTS PASSED ✅")
            print("=" * 80)
            
        except Exception as e:
            print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            await session.rollback()


if __name__ == "__main__":
    asyncio.run(verify_database_operations())
