"""
Script to decode JWT token and check user_id.
Run this to verify what user_id is in your JWT token.
"""
import sys
from jose import jwt

# Get token from command line
if len(sys.argv) < 2:
    print("Usage: python check_user_session.py <your_jwt_token>")
    print("\nTo get your token:")
    print("1. Open browser DevTools (F12)")
    print("2. Go to Application/Storage > Local Storage")
    print("3. Find 'auth_token' and copy its value")
    sys.exit(1)

token = sys.argv[1]

# Decode without verification (just to inspect)
try:
    decoded = jwt.decode(token, options={"verify_signature": False})
    print("=" * 80)
    print("JWT TOKEN CONTENTS:")
    print("=" * 80)
    print(f"User ID (sub): {decoded.get('sub')}")
    print(f"Email: {decoded.get('email')}")
    print(f"Issued At: {decoded.get('iat')}")
    print(f"Expires: {decoded.get('exp')}")
    print("=" * 80)
    print("\nNow checking if this user exists in database...")

    import asyncio
    from sqlmodel import select
    from app.database import AsyncSessionLocal
    from app.models.user import User
    from uuid import UUID

    async def check_user():
        async with AsyncSessionLocal() as session:
            user_id = UUID(decoded.get('sub'))
            result = await session.exec(select(User).where(User.id == user_id))
            user = result.first()

            if user:
                print(f"✅ User EXISTS in database:")
                print(f"   ID: {user.id}")
                print(f"   Email: {user.email}")
            else:
                print(f"❌ User NOT FOUND in database!")
                print(f"   Looking for ID: {user_id}")
                print("\n   Available users:")
                result = await session.exec(select(User))
                users = result.all()
                for u in users:
                    print(f"   - {u.id} ({u.email})")

    asyncio.run(check_user())

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
