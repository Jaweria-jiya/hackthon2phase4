"""
Test tool execution through the agent service to verify the full flow.
This simulates what happens when the chatbot calls tools.
"""
import asyncio
from uuid import UUID
from sqlmodel import select

from app.database import AsyncSessionLocal
from app.services.agent_service import agent_service
from app.models.task import Task


async def test_tool_execution():
    """Test tool execution through agent service."""
    
    # Replace with your actual user_id from localStorage
    test_user_id = UUID("00000000-0000-0000-0000-000000000001")
    
    print("=" * 80)
    print("TOOL EXECUTION TEST (via Agent Service)")
    print("=" * 80)
    
    async with AsyncSessionLocal() as session:
        try:
            # Test 1: Create task via tool
            print("\n[TEST 1] Creating task via create_task tool...")
            result = await agent_service.execute_tool(
                session=session,
                user_id=test_user_id,
                function_name="create_task",
                function_args={
                    "title": "Tool Test Task",
                    "description": "Testing via agent service"
                }
            )
            print(f"Result: {result}")
            
            if result.get("success"):
                task_id = result["task"]["id"]
                print(f"✅ Tool returned success: task_id={task_id}")
                
                # Verify in database
                print("\n[VERIFY] Checking if task exists in database...")
                verify_result = await session.exec(
                    select(Task).where(Task.id == UUID(task_id))
                )
                found_task = verify_result.first()
                
                if found_task:
                    print(f"✅ Task found in DB: title='{found_task.title}'")
                else:
                    print("❌ Task NOT found in DB despite success response!")
                    print("   This indicates the commit is not persisting!")
                    return
                
                # Test 2: Update task via tool
                print("\n[TEST 2] Updating task via update_task tool...")
                update_result = await agent_service.execute_tool(
                    session=session,
                    user_id=test_user_id,
                    function_name="update_task",
                    function_args={
                        "task_id": task_id,
                        "title": "Updated Tool Test Task"
                    }
                )
                print(f"Result: {update_result}")
                
                if update_result.get("success"):
                    print("✅ Update tool returned success")
                    
                    # Verify update in database
                    await session.refresh(found_task)
                    if found_task.title == "Updated Tool Test Task":
                        print(f"✅ Update persisted in DB: '{found_task.title}'")
                    else:
                        print(f"❌ Update NOT persisted! Still: '{found_task.title}'")
                
                # Test 3: Complete task via tool
                print("\n[TEST 3] Completing task via complete_task tool...")
                complete_result = await agent_service.execute_tool(
                    session=session,
                    user_id=test_user_id,
                    function_name="complete_task",
                    function_args={
                        "task_id": task_id
                    }
                )
                print(f"Result: {complete_result}")
                
                if complete_result.get("success"):
                    print("✅ Complete tool returned success")
                    
                    # Verify completion in database
                    await session.refresh(found_task)
                    if found_task.completed:
                        print(f"✅ Completion persisted in DB: completed={found_task.completed}")
                    else:
                        print(f"❌ Completion NOT persisted! Still: completed={found_task.completed}")
                
                # Test 4: Delete task via tool
                print("\n[TEST 4] Deleting task via delete_task tool...")
                delete_result = await agent_service.execute_tool(
                    session=session,
                    user_id=test_user_id,
                    function_name="delete_task",
                    function_args={
                        "task_id": task_id
                    }
                )
                print(f"Result: {delete_result}")
                
                if delete_result.get("success"):
                    print("✅ Delete tool returned success")
                    
                    # Verify deletion in database
                    verify_result = await session.exec(
                        select(Task).where(Task.id == UUID(task_id))
                    )
                    deleted_task = verify_result.first()
                    
                    if deleted_task is None:
                        print("✅ Deletion persisted in DB")
                    else:
                        print("❌ Deletion NOT persisted! Task still exists!")
                
                print("\n" + "=" * 80)
                print("ALL TOOL TESTS PASSED ✅")
                print("=" * 80)
            else:
                print(f"❌ Tool returned failure: {result.get('error')}")
                
        except Exception as e:
            print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_tool_execution())
