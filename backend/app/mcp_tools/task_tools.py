"""MCP tools for task manipulation via AI function calling."""
from typing import Dict, Any, Optional, List
from uuid import UUID
from datetime import date, datetime, timedelta
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
import logging
import re

from app.models.task import Task


# Configure logging
logger = logging.getLogger(__name__)


def parse_natural_date(date_str: str) -> Optional[date]:
    """
    Parse natural language date strings into date objects.

    Supports:
    - "today", "tomorrow"
    - "next week", "next month"
    - "8 feb", "feb 8", "february 8"
    - "2026-02-08" (ISO format)

    Args:
        date_str: Natural language date string

    Returns:
        date object or None if parsing fails
    """
    if not date_str:
        return None

    date_str = date_str.lower().strip()
    today = date.today()

    # Handle relative dates
    if date_str == "today":
        return today
    elif date_str == "tomorrow":
        return today + timedelta(days=1)
    elif date_str == "next week":
        return today + timedelta(days=7)
    elif date_str == "next month":
        return today + timedelta(days=30)

    # Try ISO format first
    try:
        return date.fromisoformat(date_str)
    except ValueError:
        pass

    # Try parsing "8 feb", "feb 8", "february 8" patterns
    try:
        from dateutil import parser
        parsed = parser.parse(date_str, default=datetime(today.year, today.month, today.day))
        return parsed.date()
    except:
        logger.warning(f"Could not parse date string: {date_str}")
        return None


class TaskTools:
    """MCP tools for task operations that can be called by AI."""

    def __init__(self):
        pass

    async def find_task_by_title(
        self,
        session: AsyncSession,
        user_id: UUID,
        title: str
    ) -> Optional[Task]:
        """
        Find a task by title (case-insensitive partial match).

        Args:
            session: Database session
            user_id: User ID
            title: Task title to search for

        Returns:
            Task object or None if not found
        """
        # Try exact match first
        result = await session.exec(
            select(Task).where(
                Task.user_id == user_id,
                Task.title.ilike(title)
            )
        )
        task = result.first()
        if task:
            return task

        # Try partial match
        result = await session.exec(
            select(Task).where(
                Task.user_id == user_id,
                Task.title.ilike(f"%{title}%")
            )
        )
        return result.first()

    async def create_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        title: str,
        description: Optional[str] = None,
        scheduled_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new task for the user.

        Args:
            session: Database session
            user_id: User ID
            title: Task title (required)
            description: Task description (optional)
            scheduled_date: Scheduled date in natural language or YYYY-MM-DD format (optional)

        Returns:
            Dict with task details or error
        """
        logger.info(f"[CREATE_TASK] Starting - user_id={user_id}, title='{title}'")
        try:
            # Parse scheduled_date using natural language parser
            parsed_date = None
            if scheduled_date:
                parsed_date = parse_natural_date(scheduled_date)
                if parsed_date is None:
                    logger.warning(f"[CREATE_TASK] Could not parse date: {scheduled_date}")
                else:
                    logger.info(f"[CREATE_TASK] Parsed date: {parsed_date}")

            # Default to today if no date provided
            if parsed_date is None:
                parsed_date = date.today()
                logger.info(f"[CREATE_TASK] No date provided, defaulting to today: {parsed_date}")

            # Create task
            task = Task(
                user_id=user_id,
                title=title,
                description=description,
                scheduled_date=parsed_date
            )

            logger.info(f"[CREATE_TASK] Adding task to session: {task.title}")
            session.add(task)

            logger.info(f"[CREATE_TASK] Committing to database...")
            await session.commit()
            logger.info(f"[CREATE_TASK] Commit successful")

            logger.info(f"[CREATE_TASK] Refreshing task object...")
            await session.refresh(task)
            logger.info(f"[CREATE_TASK] Refresh successful")

            # Access attributes while session is active
            task_id = task.id
            task_title = task.title
            task_completed = task.completed
            task_created_at = task.created_at

            # VERIFICATION: Query database to confirm task was persisted
            logger.info(f"[CREATE_TASK] Verifying task persistence in database...")
            verify_result = await session.exec(select(Task).where(Task.id == task_id))
            verified_task = verify_result.first()
            if verified_task:
                logger.info(f"[CREATE_TASK] ✓ VERIFIED - Task exists in DB: {verified_task.title}")
            else:
                logger.error(f"[CREATE_TASK] ✗ VERIFICATION FAILED - Task NOT found in DB after commit!")

            logger.info(f"[CREATE_TASK] SUCCESS - task_id={task_id}, title='{task_title}'")

            return {
                "success": True,
                "task": {
                    "id": str(task_id),
                    "title": task_title,
                    "description": task.description,
                    "completed": task_completed,
                    "scheduled_date": str(task.scheduled_date) if task.scheduled_date else None,
                    "created_at": task_created_at.isoformat()
                },
                "message": f"Task '{task_title}' created successfully"
            }

        except Exception as e:
            logger.error(f"[CREATE_TASK] EXCEPTION - {type(e).__name__}: {str(e)}", exc_info=True)
            await session.rollback()
            logger.error(f"[CREATE_TASK] Rolled back transaction")
            return {
                "success": False,
                "error": f"Failed to create task: {str(e)}"
            }

    async def list_tasks(
        self,
        session: AsyncSession,
        user_id: UUID,
        completed: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        List all tasks for the user.

        Args:
            session: Database session
            user_id: User ID
            completed: Filter by completion status (optional)

        Returns:
            Dict with list of tasks or error
        """
        logger.info(f"MCP Tool: list_tasks called for user_id={user_id}, completed={completed}")
        try:
            # Build query
            query = select(Task).where(Task.user_id == user_id)

            if completed is not None:
                query = query.where(Task.completed == completed)

            result = await session.exec(query)
            tasks = result.all()

            logger.info(f"MCP Tool: list_tasks succeeded, found {len(tasks)} tasks")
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
            logger.error(f"MCP Tool: list_tasks failed for user_id={user_id}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Failed to list tasks: {str(e)}"
            }

    async def get_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Get a specific task by ID.

        Args:
            session: Database session
            user_id: User ID
            task_id: Task ID

        Returns:
            Dict with task details or error
        """
        logger.info(f"MCP Tool: get_task called for user_id={user_id}, task_id={task_id}")
        try:
            # Parse task_id
            try:
                task_uuid = UUID(task_id)
            except ValueError:
                logger.warning(f"Invalid task_id format in get_task: {task_id}")
                return {
                    "success": False,
                    "error": f"Invalid task_id format: {task_id}"
                }

            # Query task
            result = await session.exec(
                select(Task).where(
                    Task.id == task_uuid,
                    Task.user_id == user_id
                )
            )
            task = result.first()

            if not task:
                logger.warning(f"MCP Tool: get_task - task not found: task_id={task_id}")
                return {
                    "success": False,
                    "error": f"Task not found: {task_id}"
                }

            logger.info(f"MCP Tool: get_task succeeded for task_id={task_id}")
            return {
                "success": True,
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "scheduled_date": str(task.scheduled_date) if task.scheduled_date else None,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                }
            }

        except Exception as e:
            logger.error(f"MCP Tool: get_task failed for task_id={task_id}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Failed to get task: {str(e)}"
            }

    async def update_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        scheduled_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update a task's details.

        Supports both UUID and title-based lookup.

        Args:
            session: Database session
            user_id: User ID
            task_id: Task ID (UUID) or task title
            title: New title (optional)
            description: New description (optional)
            scheduled_date: New scheduled date in natural language or YYYY-MM-DD (optional)

        Returns:
            Dict with updated task details or error
        """
        logger.info(f"MCP Tool: update_task called for user_id={user_id}, task_id={task_id}")
        try:
            # Try parsing as UUID first
            task = None
            try:
                task_uuid = UUID(task_id)
                result = await session.exec(
                    select(Task).where(
                        Task.id == task_uuid,
                        Task.user_id == user_id
                    )
                )
                task = result.first()
            except ValueError:
                # Not a UUID, try finding by title
                logger.info(f"task_id is not UUID, searching by title: {task_id}")
                task = await self.find_task_by_title(session, user_id, task_id)

            if not task:
                logger.warning(f"MCP Tool: update_task - task not found: task_id={task_id}")
                return {
                    "success": False,
                    "error": f"Task not found: {task_id}"
                }

            # Update fields if provided
            if title is not None:
                task.title = title

            if description is not None:
                task.description = description

            if scheduled_date is not None:
                parsed_date = parse_natural_date(scheduled_date)
                if parsed_date:
                    task.scheduled_date = parsed_date
                else:
                    logger.warning(f"Could not parse date: {scheduled_date}")

            session.add(task)
            await session.commit()
            await session.refresh(task)

            # Access attributes while session is active
            _ = task.id
            _ = task.title
            _ = task.description

            logger.info(f"MCP Tool: update_task succeeded, task_id={task.id}")
            return {
                "success": True,
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "scheduled_date": str(task.scheduled_date) if task.scheduled_date else None,
                    "updated_at": task.updated_at.isoformat()
                },
                "message": f"Task '{task.title}' updated successfully"
            }

        except Exception as e:
            await session.rollback()
            logger.error(f"MCP Tool: update_task failed for task_id={task_id}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Failed to update task: {str(e)}"
            }

    async def complete_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Toggle task completion status.

        Supports both UUID and title-based lookup.

        Args:
            session: Database session
            user_id: User ID
            task_id: Task ID (UUID) or task title

        Returns:
            Dict with updated task details or error
        """
        logger.info(f"MCP Tool: complete_task called for user_id={user_id}, task_id={task_id}")
        try:
            # Try parsing as UUID first
            task = None
            try:
                task_uuid = UUID(task_id)
                result = await session.exec(
                    select(Task).where(
                        Task.id == task_uuid,
                        Task.user_id == user_id
                    )
                )
                task = result.first()
            except ValueError:
                # Not a UUID, try finding by title
                logger.info(f"task_id is not UUID, searching by title: {task_id}")
                task = await self.find_task_by_title(session, user_id, task_id)

            if not task:
                logger.warning(f"MCP Tool: complete_task - task not found: task_id={task_id}")
                return {
                    "success": False,
                    "error": f"Task not found: {task_id}"
                }

            # Toggle completion
            task.completed = not task.completed

            session.add(task)
            await session.commit()
            await session.refresh(task)

            # Access attributes while session is active
            _ = task.id
            _ = task.title
            _ = task.completed

            logger.info(f"MCP Tool: complete_task succeeded, task_id={task.id}, completed={task.completed}")
            return {
                "success": True,
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "completed": task.completed,
                    "updated_at": task.updated_at.isoformat()
                },
                "message": f"Task '{task.title}' marked as {'completed' if task.completed else 'incomplete'}"
            }

        except Exception as e:
            await session.rollback()
            logger.error(f"MCP Tool: complete_task failed for task_id={task_id}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Failed to complete task: {str(e)}"
            }

    async def delete_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Delete a task.

        Supports both UUID and title-based lookup.

        Args:
            session: Database session
            user_id: User ID
            task_id: Task ID (UUID) or task title

        Returns:
            Dict with success status or error
        """
        logger.info(f"MCP Tool: delete_task called for user_id={user_id}, task_id={task_id}")
        try:
            # Try parsing as UUID first
            task = None
            try:
                task_uuid = UUID(task_id)
                result = await session.exec(
                    select(Task).where(
                        Task.id == task_uuid,
                        Task.user_id == user_id
                    )
                )
                task = result.first()
            except ValueError:
                # Not a UUID, try finding by title
                logger.info(f"task_id is not UUID, searching by title: {task_id}")
                task = await self.find_task_by_title(session, user_id, task_id)

            if not task:
                logger.warning(f"MCP Tool: delete_task - task not found: task_id={task_id}")
                return {
                    "success": False,
                    "error": f"Task not found: {task_id}"
                }

            task_title = task.title
            task_id_str = str(task.id)

            # Delete task
            await session.delete(task)
            await session.commit()

            logger.info(f"MCP Tool: delete_task succeeded, task_id={task_id_str}, title='{task_title}'")
            return {
                "success": True,
                "task_id": task_id_str,
                "message": f"Task '{task_title}' deleted successfully"
            }

        except Exception as e:
            await session.rollback()
            logger.error(f"MCP Tool: delete_task failed for task_id={task_id}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Failed to delete task: {str(e)}"
            }


# Singleton instance
task_tools = TaskTools()
