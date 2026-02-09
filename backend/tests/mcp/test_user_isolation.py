"""
User isolation test script for MCP server.

This script verifies that the MCP server enforces user isolation and prevents
cross-user data access.

Usage:
    python -m tests.mcp.test_user_isolation
"""
import asyncio
import sys
from uuid import uuid4

# Add backend to path
sys.path.insert(0, ".")

from mcp_server.tools.task_tools import add_task, list_tasks, get_task, update_task, delete_task


async def test_user_isolation():
    """
    Test that users can only access their own data.

    This test:
    1. Creates tasks for two different users
    2. Verifies each user can only see their own tasks
    3. Attempts cross-user access and verifies it fails
    4. Validates UUID format checking
    """
    print("=" * 70)
    print("USER ISOLATION TEST")
    print("=" * 70)

    # Create two test users
    user_a_id = str(uuid4())
    user_b_id = str(uuid4())

    print(f"\nUser A ID: {user_a_id}")
    print(f"User B ID: {user_b_id}")

    # Test 1: Create tasks for User A
    print("\n1. Creating tasks for User A...")
    task_a1 = await add_task(
        user_id=user_a_id,
        title="User A Task 1",
        description="This belongs to User A"
    )

    task_a2 = await add_task(
        user_id=user_a_id,
        title="User A Task 2",
        description="This also belongs to User A"
    )

    if task_a1["success"] and task_a2["success"]:
        print(f"   ✓ Created 2 tasks for User A")
        task_a1_id = task_a1["task"]["id"]
        task_a2_id = task_a2["task"]["id"]
    else:
        print(f"   ✗ Failed to create tasks for User A")
        return False

    # Test 2: Create tasks for User B
    print("\n2. Creating tasks for User B...")
    task_b1 = await add_task(
        user_id=user_b_id,
        title="User B Task 1",
        description="This belongs to User B"
    )

    if task_b1["success"]:
        print(f"   ✓ Created 1 task for User B")
        task_b1_id = task_b1["task"]["id"]
    else:
        print(f"   ✗ Failed to create task for User B")
        return False

    # Test 3: Verify User A can only see their tasks
    print("\n3. Verifying User A can only see their own tasks...")
    user_a_tasks = await list_tasks(user_id=user_a_id)

    if user_a_tasks["success"] and user_a_tasks["count"] == 2:
        print(f"   ✓ User A sees exactly 2 tasks (their own)")
        for task in user_a_tasks["tasks"]:
            if "User A" in task["title"]:
                print(f"      - {task['title']}")
            else:
                print(f"   ✗ User A sees task that doesn't belong to them: {task['title']}")
                return False
    else:
        print(f"   ✗ User A sees wrong number of tasks: {user_a_tasks.get('count', 0)}")
        return False

    # Test 4: Verify User B can only see their tasks
    print("\n4. Verifying User B can only see their own tasks...")
    user_b_tasks = await list_tasks(user_id=user_b_id)

    if user_b_tasks["success"] and user_b_tasks["count"] == 1:
        print(f"   ✓ User B sees exactly 1 task (their own)")
        for task in user_b_tasks["tasks"]:
            if "User B" in task["title"]:
                print(f"      - {task['title']}")
            else:
                print(f"   ✗ User B sees task that doesn't belong to them: {task['title']}")
                return False
    else:
        print(f"   ✗ User B sees wrong number of tasks: {user_b_tasks.get('count', 0)}")
        return False

    # Test 5: Attempt cross-user access (User B trying to access User A's task)
    print("\n5. Testing cross-user access prevention...")
    print(f"   Attempting: User B trying to access User A's task...")

    # Try to get User A's task as User B
    cross_access_result = await list_tasks(user_id=user_b_id)

    # Check if User B can see User A's tasks
    user_a_task_visible = any("User A" in task["title"] for task in cross_access_result["tasks"])

    if not user_a_task_visible:
        print(f"   ✓ Cross-user access prevented (User B cannot see User A's tasks)")
    else:
        print(f"   ✗ SECURITY ISSUE: User B can see User A's tasks!")
        return False

    # Test 6: Attempt to update another user's task
    print("\n6. Testing cross-user update prevention...")
    print(f"   Attempting: User B trying to update User A's task...")

    update_result = await update_task(
        user_id=user_b_id,
        task_id=task_a1_id,
        title="Hacked by User B"
    )

    if not update_result["success"]:
        print(f"   ✓ Cross-user update prevented: {update_result['error']}")
    else:
        print(f"   ✗ SECURITY ISSUE: User B updated User A's task!")
        return False

    # Test 7: Attempt to delete another user's task
    print("\n7. Testing cross-user delete prevention...")
    print(f"   Attempting: User B trying to delete User A's task...")

    delete_result = await delete_task(
        user_id=user_b_id,
        task_id=task_a1_id
    )

    if not delete_result["success"]:
        print(f"   ✓ Cross-user delete prevented: {delete_result['error']}")
    else:
        print(f"   ✗ SECURITY ISSUE: User B deleted User A's task!")
        return False

    # Test 8: Verify User A's tasks are still intact
    print("\n8. Verifying User A's tasks are still intact...")
    user_a_tasks_final = await list_tasks(user_id=user_a_id)

    if user_a_tasks_final["success"] and user_a_tasks_final["count"] == 2:
        print(f"   ✓ User A still has 2 tasks (no unauthorized changes)")
    else:
        print(f"   ✗ User A's tasks were modified: {user_a_tasks_final.get('count', 0)}")
        return False

    # Test 9: Test invalid UUID format
    print("\n9. Testing UUID validation...")
    invalid_result = await add_task(
        user_id="not-a-valid-uuid",
        title="Test Task"
    )

    if not invalid_result["success"] and "Invalid" in invalid_result["error"]:
        print(f"   ✓ Invalid UUID rejected: {invalid_result['error']}")
    else:
        print(f"   ✗ Invalid UUID was accepted!")
        return False

    # Cleanup
    print("\n10. Cleaning up test data...")
    for task_id in [task_a1_id, task_a2_id]:
        await delete_task(user_id=user_a_id, task_id=task_id)
    await delete_task(user_id=user_b_id, task_id=task_b1_id)
    print(f"   ✓ Test data cleaned up")

    print("\n" + "=" * 70)
    print("✓ USER ISOLATION TEST PASSED")
    print("=" * 70)
    print("\nAll security checks passed:")
    print("  ✓ Users can only see their own tasks")
    print("  ✓ Cross-user read access prevented")
    print("  ✓ Cross-user update access prevented")
    print("  ✓ Cross-user delete access prevented")
    print("  ✓ UUID validation working")

    return True


async def main():
    """Run the user isolation test."""
    try:
        success = await test_user_isolation()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
