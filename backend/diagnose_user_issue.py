"""
Quick diagnostic to identify the user_id mismatch issue.
This will check all users in the database and help you fix the problem.
"""
import asyncio
from sqlmodel import select
from app.database import AsyncSessionLocal
from app.models.user import User

async def diagnose():
    print("=" * 80)
    print("TASK PERSISTENCE DIAGNOSTIC")
    print("=" * 80)

    async with AsyncSessionLocal() as session:
        # Get all users
        result = await session.exec(select(User))
        users = result.all()

        print(f"\nFound {len(users)} user(s) in database:\n")

        for i, user in enumerate(users, 1):
            print(f"{i}. Email: {user.email}")
            print(f"   User ID: {user.id}")
            print(f"   Created: {user.created_at}")
            print()

        print("=" * 80)
        print("INSTRUCTIONS TO FIX:")
        print("=" * 80)

        if len(users) == 0:
            print("\n❌ NO USERS FOUND IN DATABASE!")
            print("\nYou need to create an account:")
            print("1. Go to: http://localhost:3000/signup")
            print("2. Create a new account")
            print("3. Log in with your new credentials")
            print("4. Try creating tasks via chat")
        else:
            print("\n✓ Users exist in database")
            print("\nTo fix the task persistence issue:")
            print("\n1. Open your browser and go to: http://localhost:3000")
            print("2. Press F12 to open DevTools")
            print("3. Go to Application tab → Local Storage → http://localhost:3000")
            print("4. Click 'Clear All' or delete these keys:")
            print("   - auth_token")
            print("   - user_id")
            print("   - user_email")
            print("\n5. Close DevTools")
            print("6. Go to: http://localhost:3000/signin")
            print(f"7. Log in with one of these emails:")
            for user in users:
                print(f"   - {user.email}")
            print("\n8. After login, try creating a task via chat")
            print("\nThe issue is that your browser has an old JWT token with a")
            print("user_id that doesn't exist in the database anymore.")
            print("Clearing localStorage and logging in fresh will fix it.")

        print("\n" + "=" * 80)

if __name__ == "__main__":
    asyncio.run(diagnose())
