"""
Stateless execution test script for MCP server.

This script verifies that the MCP server executes tools in a stateless manner
with no shared state between calls and proper session cleanup.

Usage:
    python -m tests.mcp.test_stateless
"""
import asyncio
import sys
from uuid import uuid4

# Add backend to path
sys.path.insert(0, ".")

from mcp_server.tools.task_tools import add_task, list_tasks, delete_task
from mcp_server.database import get_pool_status


async def test_stateless_execution():
    """
    Test that multiple tool calls don't share state.

    This test:
    1. Executes the same tool multiple times
    2. Verifies no state leaks between calls
    3. Checks session cleanup after each call
    4. Monitors connection pool status
    """
    print("=" * 70)
    print("STATELESS EXECUTION TEST")
    print("=" * 70)

    # Test user ID
    test_user_id = str(uuid4())
    print(f"\nTest User ID: {test_user_id}")

    # Test 1: Multiple add_task calls
    print("\n1. Testing multiple add_task calls...")
    for i in range(5):
        result = await add_task(
            user_id=test_user_id,
            title=f"Test Task {i+1}",
            description=f"Description for task {i+1}"
        )

        if result["success"]:
            print(f"   ✓ Task {i+1} created: {result['task']['id']}")
        else:
            print(f"   ✗ Task {i+1} failed: {result['error']}")
            return False

    # Check pool status after multiple calls
    pool_status = get_pool_status()
    print(f"\n   Pool status after 5 calls:")
    print(f"   - Pool class: {pool_status['pool_class']}")
    print(f"   - Pool size: {pool_status['pool_size']}")
    print(f"   - Checked out: {pool_status['checked_out']}")

    # Test 2: Verify no state leaks
    print("\n2. Testing state isolation...")
    result1 = await list_tasks(user_id=test_user_id)
    result2 = await list_tasks(user_id=test_user_id)

    if result1["count"] == result2["count"] == 5:
        print(f"   ✓ Both calls returned same count: {result1['count']}")
    else:
        print(f"   ✗ State leak detected: {result1['count']} vs {result2['count']}")
        return False

    # Test 3: Verify session cleanup
    print("\n3. Testing session cleanup...")

    # Execute 10 rapid calls
    tasks = []
    for i in range(10):
        tasks.append(list_tasks(user_id=test_user_id))

    results = await asyncio.gather(*tasks)

    success_count = sum(1 for r in results if r["success"])
    print(f"   ✓ {success_count}/10 concurrent calls succeeded")

    # Check pool status after concurrent calls
    pool_status = get_pool_status()
    print(f"\n   Pool status after 10 concurrent calls:")
    print(f"   - Checked out: {pool_status['checked_out']}")

    if pool_status['checked_out'] == 0:
        print(f"   ✓ All sessions cleaned up (0 checked out)")
    else:
        print(f"   ⚠ Warning: {pool_status['checked_out']} sessions still checked out")

    # Test 4: Cleanup test data
    print("\n4. Cleaning up test data...")
    list_result = await list_tasks(user_id=test_user_id)

    for task in list_result["tasks"]:
        delete_result = await delete_task(
            user_id=test_user_id,
            task_id=task["id"]
        )
        if delete_result["success"]:
            print(f"   ✓ Deleted task: {task['title']}")

    # Final verification
    final_list = await list_tasks(user_id=test_user_id)
    if final_list["count"] == 0:
        print(f"\n   ✓ All test data cleaned up")
    else:
        print(f"\n   ⚠ Warning: {final_list['count']} tasks remain")

    print("\n" + "=" * 70)
    print("✓ STATELESS EXECUTION TEST PASSED")
    print("=" * 70)

    return True


async def main():
    """Run the stateless execution test."""
    try:
        success = await test_stateless_execution()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
