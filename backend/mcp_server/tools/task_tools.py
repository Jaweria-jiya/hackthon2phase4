"""Task management tools for MCP server."""
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import date
import logging
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.task import Task
from app.database import engine

logger = logging.getLogger(__name__)


async def add_task(
    user_id: str,
    title: str,
    description: Optional[str] = None,
    scheduled_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Add a new task for the user.

    Args:
        user_id: User ID (UUID string)
        title: Task title
        description: Optional task description
        scheduled_date: Optional scheduled date (YYYY-MM-DD format)

    Returns:
        Dict with task details or error
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        return {"success": False, "error": f"Invalid user_id format: {user_id}"}

    # Parse scheduled_date if provided
    parsed_date = None
    if scheduled_date:
        try:
            parsed_date = date.fromisoformat(scheduled_date)
        except ValueError:
            return {
                "success": False,
                "error": f"Invalid date format: {scheduled_date}. Use YYYY-MM-DD."
            }

    try:
        logger.debug(f"Creating session for add_task (user_id={user_id})")
        async with AsyncSession(engine) as session:
            logger.debug(f"Session created for add_task")
            task = Task(
                user_id=user_uuid,
                title=title,
                description=description,
                scheduled_date=parsed_date
            )
            session.add(task)
            await session.commit()
            await session.refresh(task)
            logger.debug(f"Session closed for add_task")

            return {
                "success": True,
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "scheduled_date": str(task.scheduled_date) if task.scheduled_date else None,
                    "created_at": task.created_at.isoformat()
                }
            }
    except Exception as e:
        logger.error(f"Error in add_task: {str(e)}")
        return {"success": False, "error": f"Failed to create task: {str(e)}"}


async def list_tasks(
    user_id: str,
    completed: Optional[bool] = None
) -> Dict[str, Any]:
    """
    List all tasks for the user.

    Args:
        user_id: User ID (UUID string)
        completed: Optional filter by completion status

    Returns:
        Dict with list of tasks or error
    """
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        return {"success": False, "error": f"Invalid user_id format: {user_id}"}

    try:
        logger.debug(f"Creating session for list_tasks (user_id={user_id})")
        async with AsyncSession(engine) as session:
            logger.debug(f"Session created for list_tasks")
            query = select(Task).where(Task.user_id == user_uuid)

            if completed is not None:
                query = query.where(Task.completed == completed)

            result = await session.exec(query)
            tasks = result.all()
            logger.debug(f"Session closed for list_tasks")

            return {
                "success": True,
                "tasks": [
                    {
                        "id": str(task.id),
                        "title": task.title,
                        "description": task.description,
                        "completed": task.completed,
                        "scheduled_date": str(task.scheduled_date) if task.scheduled_date else None,
                        "created_at": task.created_at.isoformat()
                    }
                    for task in tasks
                ],
                "count": len(tasks)
            }
    except Exception as e:
        logger.error(f"Error in list_tasks: {str(e)}")
        return {"success": False, "error": f"Failed to list tasks: {str(e)}"}


async def update_task(
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    scheduled_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update a task.

    Args:
        user_id: User ID (UUID string)
        task_id: Task ID (UUID string)
        title: Optional new title
        description: Optional new description
        scheduled_date: Optional new scheduled date (YYYY-MM-DD format)

    Returns:
        Dict with updated task details or error
    """
    try:
        user_uuid = UUID(user_id)
        task_uuid = UUID(task_id)
    except ValueError as e:
        return {"success": False, "error": f"Invalid UUID format: {str(e)}"}

    # Parse scheduled_date if provided
    parsed_date = None
    if scheduled_date:
        try:
            parsed_date = date.fromisoformat(scheduled_date)
        except ValueError:
            return {
                "success": False,
                "error": f"Invalid date format: {scheduled_date}. Use YYYY-MM-DD."
            }

    try:
        logger.debug(f"Creating session for update_task (user_id={user_id}, task_id={task_id})")
        async with AsyncSession(engine) as session:
            logger.debug(f"Session created for update_task")
            result = await session.exec(
                select(Task).where(
                    Task.id == task_uuid,
                    Task.user_id == user_uuid
                )
            )
            task = result.first()

            if not task:
                logger.warning(f"Task not found: {task_id} for user {user_id}")
                return {"success": False, "error": f"Task not found: {task_id}"}

            # Update fields
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            if scheduled_date is not None:
                task.scheduled_date = parsed_date

            session.add(task)
            await session.commit()
            await session.refresh(task)
            logger.debug(f"Session closed for update_task")

            return {
                "success": True,
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "scheduled_date": str(task.scheduled_date) if task.scheduled_date else None,
                    "updated_at": task.updated_at.isoformat()
                }
            }
    except Exception as e:
        logger.error(f"Error in update_task: {str(e)}")
        return {"success": False, "error": f"Failed to update task: {str(e)}"}


async def delete_task(
    user_id: str,
    task_id: str
) -> Dict[str, Any]:
    """
    Delete a task.

    Args:
        user_id: User ID (UUID string)
        task_id: Task ID (UUID string)

    Returns:
        Dict with success status or error
    """
    try:
        user_uuid = UUID(user_id)
        task_uuid = UUID(task_id)
    except ValueError as e:
        return {"success": False, "error": f"Invalid UUID format: {str(e)}"}

    try:
        logger.debug(f"Creating session for delete_task (user_id={user_id}, task_id={task_id})")
        async with AsyncSession(engine) as session:
            logger.debug(f"Session created for delete_task")
            result = await session.exec(
                select(Task).where(
                    Task.id == task_uuid,
                    Task.user_id == user_uuid
                )
            )
            task = result.first()

            if not task:
                logger.warning(f"Task not found: {task_id} for user {user_id}")
                return {"success": False, "error": f"Task not found: {task_id}"}

            task_title = task.title
            await session.delete(task)
            await session.commit()
            logger.debug(f"Session closed for delete_task")

            return {
                "success": True,
                "message": f"Task '{task_title}' deleted successfully"
            }
    except Exception as e:
        logger.error(f"Error in delete_task: {str(e)}")
        return {"success": False, "error": f"Failed to delete task: {str(e)}"}


async def complete_task(
    user_id: str,
    task_id: str
) -> Dict[str, Any]:
    """
    Toggle task completion status.

    Args:
        user_id: User ID (UUID string)
        task_id: Task ID (UUID string)

    Returns:
        Dict with updated task details or error
    """
    try:
        user_uuid = UUID(user_id)
        task_uuid = UUID(task_id)
    except ValueError as e:
        return {"success": False, "error": f"Invalid UUID format: {str(e)}"}

    try:
        logger.debug(f"Creating session for complete_task (user_id={user_id}, task_id={task_id})")
        async with AsyncSession(engine) as session:
            logger.debug(f"Session created for complete_task")
            result = await session.exec(
                select(Task).where(
                    Task.id == task_uuid,
                    Task.user_id == user_uuid
                )
            )
            task = result.first()

            if not task:
                logger.warning(f"Task not found: {task_id} for user {user_id}")
                return {"success": False, "error": f"Task not found: {task_id}"}

            # Toggle completion
            task.completed = not task.completed

            session.add(task)
            await session.commit()
            await session.refresh(task)
            logger.debug(f"Session closed for complete_task")

            return {
                "success": True,
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "completed": task.completed,
                    "updated_at": task.updated_at.isoformat()
                },
                "message": f"Task marked as {'completed' if task.completed else 'incomplete'}"
            }
    except Exception as e:
        logger.error(f"Error in complete_task: {str(e)}")
        return {"success": False, "error": f"Failed to complete task: {str(e)}"}
