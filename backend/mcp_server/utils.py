"""Utility functions for MCP server.

This module provides helper functions for response formatting, validation,
and other common operations.
"""
import logging
from typing import Dict, Any, List
from uuid import UUID

logger = logging.getLogger(__name__)


def validate_uuid(uuid_string: str, field_name: str = "ID") -> tuple[bool, str | None]:
    """
    Validate UUID format.

    Args:
        uuid_string: String to validate as UUID
        field_name: Name of the field for error messages

    Returns:
        Tuple of (is_valid, error_message)
        - (True, None) if valid
        - (False, error_message) if invalid
    """
    try:
        UUID(uuid_string)
        return True, None
    except ValueError:
        return False, f"Invalid {field_name} format: {uuid_string}. Must be a valid UUID."


def format_task_list(tasks: List[Dict[str, Any]]) -> str:
    """
    Format a list of tasks as human-readable text.

    Args:
        tasks: List of task dictionaries

    Returns:
        Formatted string with task list
    """
    if not tasks:
        return "No tasks found."

    text = f"Found {len(tasks)} task(s):\n\n"
    for task in tasks:
        status = "✓" if task.get("completed") else "○"
        text += f"{status} {task['title']}\n"

        if task.get("description"):
            text += f"  Description: {task['description']}\n"

        if task.get("scheduled_date"):
            text += f"  Scheduled: {task['scheduled_date']}\n"

        text += f"  ID: {task['id']}\n\n"

    return text


def format_single_task(task: Dict[str, Any], include_message: str = None) -> str:
    """
    Format a single task as human-readable text.

    Args:
        task: Task dictionary
        include_message: Optional message to append

    Returns:
        Formatted string with task details
    """
    status = "✓" if task.get("completed") else "○"
    text = f"{status} {task['title']}\n"

    if task.get("description"):
        text += f"Description: {task['description']}\n"

    if task.get("scheduled_date"):
        text += f"Scheduled: {task['scheduled_date']}\n"

    text += f"ID: {task['id']}\n"

    if include_message:
        text += f"\n{include_message}"

    return text


def format_success_message(message: str) -> str:
    """
    Format a success message.

    Args:
        message: Success message text

    Returns:
        Formatted success message
    """
    return f"✓ {message}"


def format_error_message(error: str) -> str:
    """
    Format an error message.

    Args:
        error: Error message text

    Returns:
        Formatted error message
    """
    return f"✗ Error: {error}"


def format_tool_result(result: Dict[str, Any]) -> str:
    """
    Format a tool execution result as human-readable text.

    This function handles different result types (task list, single task, message)
    and formats them appropriately.

    Args:
        result: Tool execution result dictionary

    Returns:
        Formatted string for display
    """
    if not result.get("success"):
        return format_error_message(result.get("error", "Unknown error"))

    # Handle different result types
    if "tasks" in result:
        # List tasks result
        return format_task_list(result["tasks"])

    elif "task" in result:
        # Single task result
        message = result.get("message")
        return format_single_task(result["task"], include_message=message)

    elif "message" in result:
        # Simple message result
        return format_success_message(result["message"])

    else:
        # Generic success
        return format_success_message("Operation completed successfully.")


def log_tool_execution(tool_name: str, user_id: str, arguments: Dict[str, Any], success: bool):
    """
    Log tool execution for monitoring and debugging.

    Args:
        tool_name: Name of the tool executed
        user_id: User ID who executed the tool
        arguments: Tool arguments (excluding user_id)
        success: Whether execution was successful
    """
    status = "SUCCESS" if success else "FAILED"
    logger.info(
        f"Tool execution: {tool_name} | User: {user_id} | Status: {status} | Args: {arguments}"
    )


def log_session_lifecycle(action: str, session_id: str = None):
    """
    Log database session lifecycle events.

    Args:
        action: Action performed (created, closed, error)
        session_id: Optional session identifier
    """
    if session_id:
        logger.debug(f"Session {action}: {session_id}")
    else:
        logger.debug(f"Session {action}")
