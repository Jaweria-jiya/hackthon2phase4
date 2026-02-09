# Task Persistence Issue - Diagnostic Guide

## Problem
Tasks show success toasters but don't persist to database.

## Root Cause Identified
The `user_id` stored in browser localStorage doesn't exist in the database, causing foreign key constraint violations when creating tasks.

## How to Diagnose

### Step 1: Check Your Browser's localStorage

1. Open your browser and go to the app (http://localhost:3000)
2. Press F12 to open DevTools
3. Go to **Application** tab (Chrome) or **Storage** tab (Firefox)
4. Click on **Local Storage** → `http://localhost:3000`
5. Find these keys:
   - `user_id` - Copy this value
   - `auth_token` - Copy this value
   - `user_email` - Note this value

### Step 2: Check If User Exists in Database

Run this command in the backend directory:

```bash
cd backend
python -c "
import asyncio
from sqlmodel import select
from app.database import AsyncSessionLocal
from app.models.user import User
from uuid import UUID

async def check():
    # Replace with YOUR user_id from localStorage
    user_id = 'PASTE_YOUR_USER_ID_HERE'

    async with AsyncSessionLocal() as session:
        try:
            user_uuid = UUID(user_id)
            result = await session.exec(select(User).where(User.id == user_uuid))
            user = result.first()

            if user:
                print(f'✓ User EXISTS: {user.email} (ID: {user.id})')
            else:
                print(f'✗ User NOT FOUND: {user_id}')
                print('\nAvailable users in database:')
                all_users = await session.exec(select(User))
                for u in all_users.all():
                    print(f'  - {u.id} ({u.email})')
        except Exception as e:
            print(f'Error: {e}')

asyncio.run(check())
"
```

## Solutions

### Solution 1: Clear Browser Storage and Re-login (Recommended)

1. In DevTools → Application/Storage → Local Storage
2. Right-click on `http://localhost:3000` → **Clear**
3. Close DevTools
4. Go to http://localhost:3000/signin
5. Log in with your credentials
6. Try creating a task via chat

### Solution 2: Use Existing Account

If you have an existing account in the database:

1. Log out from the app
2. Log in with the email that exists in the database
3. The login will generate a new JWT with the correct user_id

### Solution 3: Create New Account

1. Go to http://localhost:3000/signup
2. Create a new account
3. Log in with the new credentials
4. Try creating tasks

## Verify the Fix

After logging in fresh:

1. Open chat: http://localhost:3000/dashboard/chat
2. Type: "add a task to test persistence"
3. Check if task appears in: http://localhost:3000/dashboard/tasks
4. Check backend logs for any errors

## Backend Logs to Monitor

The backend now logs user verification:
```
[CHAT ROUTER] User exists in DB: True/False
```

If you see `False`, the user_id doesn't exist and tasks will fail to persist.

## Technical Details

**Why this happens:**
- JWT tokens contain user_id from when they were issued
- If database was reset/migrated after login, old user_id becomes invalid
- Frontend still uses old token with non-existent user_id
- Task creation fails with foreign key constraint violation

**The fix:**
- Clear localStorage to remove stale tokens
- Log in again to get fresh JWT with valid user_id
