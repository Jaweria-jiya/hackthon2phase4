"""
Manual test script for conversation continuity across server restarts.

This script verifies that the stateless architecture correctly persists
conversation state in the database, allowing conversations to continue
seamlessly after server restarts.

Test Procedure:
1. Start the backend server
2. Run this script to create a conversation and task
3. Stop the backend server
4. Restart the backend server
5. Run this script again to continue the conversation
6. Verify the agent remembers the previous context

Usage:
    # First run (server running)
    python tests/manual/test_server_restart.py --step 1

    # Stop server, restart server

    # Second run (server restarted)
    python tests/manual/test_server_restart.py --step 2
"""
import asyncio
import argparse
import json
from pathlib import Path
from httpx import AsyncClient
from datetime import datetime


# Configuration
API_BASE_URL = "http://localhost:4000"
TEST_USER_ID = "550e8400-e29b-41d4-a716-446655440000"
TEST_TOKEN = "test_jwt_token_here"  # Replace with valid JWT token
STATE_FILE = Path(__file__).parent / "restart_test_state.json"


async def step_1_create_conversation():
    """
    Step 1: Create a conversation and task before server restart.
    """
    print("\n" + "="*70)
    print("STEP 1: Creating conversation and task (before server restart)")
    print("="*70 + "\n")

    async with AsyncClient(base_url=API_BASE_URL, timeout=30.0) as client:
        # Create a task via natural language
        print("1. Sending message: 'Add a task to buy groceries for the party'")
        response = await client.post(
            f"/api/{TEST_USER_ID}/chat",
            json={"message": "Add a task to buy groceries for the party"},
            headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )

        if response.status_code != 200:
            print(f"❌ Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return

        data = response.json()
        conversation_id = data["conversation_id"]
        assistant_response = data["assistant_message"]["content"]

        print(f"✓ Conversation created: {conversation_id}")
        print(f"✓ Assistant response: {assistant_response[:100]}...")

        # Save state for step 2
        state = {
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat(),
            "first_message": "Add a task to buy groceries for the party",
            "assistant_response": assistant_response
        }

        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)

        print(f"\n✓ State saved to: {STATE_FILE}")
        print("\n" + "="*70)
        print("NOW: Stop the backend server and restart it")
        print("THEN: Run this script with --step 2")
        print("="*70 + "\n")


async def step_2_continue_conversation():
    """
    Step 2: Continue the conversation after server restart.
    """
    print("\n" + "="*70)
    print("STEP 2: Continuing conversation (after server restart)")
    print("="*70 + "\n")

    # Load state from step 1
    if not STATE_FILE.exists():
        print("❌ Error: State file not found. Run --step 1 first.")
        return

    with open(STATE_FILE, "r") as f:
        state = json.load(f)

    conversation_id = state["conversation_id"]
    print(f"✓ Loaded conversation: {conversation_id}")
    print(f"✓ Previous message: {state['first_message']}")
    print(f"✓ Previous response: {state['assistant_response'][:80]}...\n")

    async with AsyncClient(base_url=API_BASE_URL, timeout=30.0) as client:
        # Continue conversation by referencing previous context
        print("2. Sending message: 'Actually, change the task title to buy snacks'")
        response = await client.post(
            f"/api/{TEST_USER_ID}/chat",
            json={
                "message": "Actually, change the task title to buy snacks",
                "conversation_id": conversation_id
            },
            headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )

        if response.status_code != 200:
            print(f"❌ Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return

        data = response.json()
        assistant_response = data["assistant_message"]["content"]

        print(f"✓ Conversation continued: {data['conversation_id']}")
        print(f"✓ Assistant response: {assistant_response}")

        # Verify conversation_id is the same
        if data["conversation_id"] == conversation_id:
            print("\n✅ SUCCESS: Conversation continuity verified!")
            print("   The agent maintained context across server restart.")
        else:
            print("\n❌ FAILURE: Conversation ID changed!")
            print(f"   Expected: {conversation_id}")
            print(f"   Got: {data['conversation_id']}")

        # Test 3: Verify agent remembers the task
        print("\n3. Sending message: 'What tasks do I have?'")
        response = await client.post(
            f"/api/{TEST_USER_ID}/chat",
            json={
                "message": "What tasks do I have?",
                "conversation_id": conversation_id
            },
            headers={"Authorization": f"Bearer {TEST_TOKEN}"}
        )

        if response.status_code != 200:
            print(f"❌ Error: {response.status_code}")
            return

        data = response.json()
        assistant_response = data["assistant_message"]["content"]

        print(f"✓ Assistant response: {assistant_response}")

        if "snacks" in assistant_response.lower() or "groceries" in assistant_response.lower():
            print("\n✅ SUCCESS: Agent remembers the task!")
        else:
            print("\n⚠️  WARNING: Agent response doesn't mention the task")

    print("\n" + "="*70)
    print("TEST COMPLETE")
    print("="*70 + "\n")

    # Clean up state file
    STATE_FILE.unlink()
    print(f"✓ Cleaned up state file: {STATE_FILE}")


async def main():
    parser = argparse.ArgumentParser(
        description="Test conversation continuity across server restarts"
    )
    parser.add_argument(
        "--step",
        type=int,
        choices=[1, 2],
        required=True,
        help="Test step: 1 (before restart) or 2 (after restart)"
    )
    args = parser.parse_args()

    if args.step == 1:
        await step_1_create_conversation()
    elif args.step == 2:
        await step_2_continue_conversation()


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║  Manual Test: Conversation Continuity Across Server Restart  ║
    ║  Phase 4 (US2) - Stateless Architecture Validation           ║
    ╚══════════════════════════════════════════════════════════════╝

    This test verifies that conversation state persists in the database
    and can be resumed after server restarts (stateless architecture).

    Prerequisites:
    ✓ Backend server running on http://localhost:4000
    ✓ Valid JWT token configured in this script
    ✓ PostgreSQL database running

    Test Steps:
    1. Run: python tests/manual/test_server_restart.py --step 1
    2. Stop the backend server (Ctrl+C)
    3. Restart the backend server
    4. Run: python tests/manual/test_server_restart.py --step 2

    Expected Result:
    ✅ Conversation continues seamlessly after restart
    ✅ Agent maintains context from before restart
    ✅ conversation_id remains the same
    """)

    asyncio.run(main())
