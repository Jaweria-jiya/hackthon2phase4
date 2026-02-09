# Data Model - MCP Server

## Overview

The MCP server reuses the existing Phase II data models without modification. This ensures consistency and eliminates duplicate schema definitions.

---

## Entity: Task

**Source**: `backend/app/models/task.py` (Phase II)

**Description**: Represents a user's task with completion tracking and scheduling.

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Auto-generated | Unique task identifier |
| `user_id` | UUID | Foreign Key (users.id), Required, Indexed | Owner of the task |
| `title` | VARCHAR(500) | Required, 1-500 chars | Task title/name |
| `description` | TEXT | Optional | Detailed task description |
| `scheduled_date` | DATE | Optional | When task is scheduled |
| `completed` | BOOLEAN | Required, Default: false | Completion status |
| `created_at` | TIMESTAMP | Required, Auto-generated | Creation timestamp |
| `updated_at` | TIMESTAMP | Required, Auto-updated | Last modification timestamp |

### Relationships

- **User**: Many-to-One relationship with `users` table
  - Foreign key: `user_id` → `users.id`
  - Cascade: DELETE (when user deleted, tasks deleted)

### Indexes

1. **Primary Index**: `id` (UUID)
2. **User Index**: `user_id` (for filtering by user)
3. **Composite Index**: `(user_id, completed)` (for filtered queries)

### Validation Rules

1. **Title**:
   - Required (non-null)
   - Length: 1-500 characters
   - No leading/trailing whitespace

2. **User ID**:
   - Must be valid UUID format
   - Must reference existing user in `users` table
   - Cannot be null

3. **Scheduled Date**:
   - Optional
   - Must be valid date format (YYYY-MM-DD)
   - No past date validation (allows historical tasks)

4. **Completed**:
   - Boolean only (true/false)
   - Defaults to false on creation

### State Transitions

```
[Created] → completed=false
    ↓
[Toggle Complete] → completed=true
    ↓
[Toggle Complete] → completed=false
    ↓
[Delete] → (removed from database)
```

### Database Schema (SQL)

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    scheduled_date DATE,
    completed BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_user_completed ON tasks(user_id, completed);
```

### SQLModel Definition

```python
from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4
from datetime import datetime, date
from typing import Optional

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=500, min_length=1)
    description: Optional[str] = None
    scheduled_date: Optional[date] = None
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## Entity: User (Reference Only)

**Source**: `backend/app/models/user.py` (Phase II)

**Description**: User account for authentication and task ownership.

### Fields (Relevant to MCP Server)

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique user identifier |
| `email` | VARCHAR(255) | User email (unique) |
| `created_at` | TIMESTAMP | Account creation time |

**Note**: MCP server does not create or modify users. User ID is passed as parameter to all tools.

---

## Data Flow

### Tool Call → Database

```
MCP Client
    ↓ (tool call with user_id)
MCP Server
    ↓ (validate user_id format)
Tool Function
    ↓ (create AsyncSession)
SQLModel ORM
    ↓ (generate SQL query)
PostgreSQL Database
    ↓ (execute with user_id filter)
Result
    ↓ (format response)
MCP Client
```

### User Isolation Pattern

All database queries include user_id filter:

```python
# List tasks
query = select(Task).where(Task.user_id == user_uuid)

# Get specific task
query = select(Task).where(
    Task.id == task_uuid,
    Task.user_id == user_uuid  # Ensures user owns task
)

# Update task
query = select(Task).where(
    Task.id == task_uuid,
    Task.user_id == user_uuid  # Prevents cross-user updates
)
```

---

## Data Validation

### Input Validation (MCP Tools)

1. **User ID Validation**:
   ```python
   try:
       user_uuid = UUID(user_id)
   except ValueError:
       return {"success": False, "error": "Invalid user_id format"}
   ```

2. **Task ID Validation**:
   ```python
   try:
       task_uuid = UUID(task_id)
   except ValueError:
       return {"success": False, "error": "Invalid task_id format"}
   ```

3. **Date Validation**:
   ```python
   try:
       parsed_date = date.fromisoformat(scheduled_date)
   except ValueError:
       return {"success": False, "error": "Invalid date format. Use YYYY-MM-DD"}
   ```

### Database Constraints

1. **Foreign Key Constraint**:
   - `user_id` must reference existing user
   - Prevents orphaned tasks
   - Enforced at database level

2. **Not Null Constraints**:
   - `user_id`, `title`, `completed` cannot be null
   - Enforced at database level

3. **Length Constraints**:
   - `title` max 500 characters
   - Enforced at ORM level

---

## Data Access Patterns

### Read Operations

1. **List All Tasks**:
   ```sql
   SELECT * FROM tasks
   WHERE user_id = $1
   ORDER BY created_at DESC;
   ```

2. **List Filtered Tasks**:
   ```sql
   SELECT * FROM tasks
   WHERE user_id = $1 AND completed = $2
   ORDER BY created_at DESC;
   ```

3. **Get Single Task**:
   ```sql
   SELECT * FROM tasks
   WHERE id = $1 AND user_id = $2;
   ```

### Write Operations

1. **Create Task**:
   ```sql
   INSERT INTO tasks (id, user_id, title, description, scheduled_date, completed, created_at, updated_at)
   VALUES ($1, $2, $3, $4, $5, false, NOW(), NOW());
   ```

2. **Update Task**:
   ```sql
   UPDATE tasks
   SET title = $1, description = $2, scheduled_date = $3, updated_at = NOW()
   WHERE id = $4 AND user_id = $5;
   ```

3. **Toggle Completion**:
   ```sql
   UPDATE tasks
   SET completed = NOT completed, updated_at = NOW()
   WHERE id = $1 AND user_id = $2;
   ```

4. **Delete Task**:
   ```sql
   DELETE FROM tasks
   WHERE id = $1 AND user_id = $2;
   ```

---

## Performance Considerations

### Query Optimization

1. **Indexed Queries**: All queries use indexed columns (user_id, id)
2. **No N+1 Queries**: Single query per operation
3. **Connection Pooling**: Automatic via SQLAlchemy
4. **Query Caching**: SQLAlchemy query cache enabled

### Expected Performance

- **List tasks**: < 100ms (with index)
- **Get task**: < 50ms (primary key lookup)
- **Create task**: < 150ms (insert + refresh)
- **Update task**: < 100ms (update + refresh)
- **Delete task**: < 80ms (delete only)

---

## Data Consistency

### Transaction Management

All write operations use database transactions:

```python
async with AsyncSession(engine) as session:
    # Begin transaction (implicit)
    task = Task(...)
    session.add(task)
    await session.commit()  # Commit or rollback on error
    await session.refresh(task)  # Get updated values
```

### Referential Integrity

- Foreign key constraints ensure user exists
- Cascade delete removes tasks when user deleted
- No orphaned tasks possible

---

## Data Migration

**Note**: No new tables or migrations required. MCP server uses existing Phase II schema.

**Existing Migration**: `backend/alembic/versions/001_create_tasks_table.py`

---

## Data Security

### User Isolation

- All queries filter by user_id
- No cross-user data access possible
- Database-level enforcement via WHERE clauses

### SQL Injection Protection

- SQLModel ORM prevents SQL injection
- Parameterized queries only
- No raw SQL execution

### Data Validation

- UUID format validation
- String length validation
- Date format validation
- Type checking via Pydantic

---

## Summary

The MCP server leverages the existing Phase II Task model without modification, ensuring:
- ✅ Single source of truth for data schema
- ✅ Automatic consistency with REST API
- ✅ No duplicate model definitions
- ✅ Proven validation rules
- ✅ Established database constraints
- ✅ Optimized query patterns
