"""MCP tool registry with JSON schemas for OpenAI function calling."""
from typing import List, Dict, Any, Optional


def get_tool_schemas() -> List[Dict[str, Any]]:
    """
    Get JSON schemas for all MCP tools.

    These schemas are passed to OpenAI's chat completion API to enable
    function calling. The AI can then decide when to call these tools
    based on user requests.

    Returns:
        List of tool schemas in OpenAI function calling format
    """
    return [
        {
            "type": "function",
            "function": {
                "name": "create_task",
                "description": "Create a new task for the user. Use this when the user asks to create, add, or make a new task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "The title or name of the task (required)"
                        },
                        "description": {
                            "type": "string",
                            "description": "Additional details or description for the task (optional)"
                        },
                        "scheduled_date": {
                            "type": "string",
                            "description": "The date when the task is scheduled in YYYY-MM-DD format (optional). Example: 2026-02-15"
                        }
                    },
                    "required": ["title"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "list_tasks",
                "description": "List all tasks for the user. Use this when the user asks to see, show, list, or view their tasks.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "completed": {
                            "type": "boolean",
                            "description": "Filter by completion status. True for completed tasks, false for incomplete tasks, omit for all tasks (optional)"
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_task",
                "description": "Get details of a specific task by ID. Use this when the user asks about a specific task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The UUID of the task to retrieve (required)"
                        }
                    },
                    "required": ["task_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_task",
                "description": "Update a task's title, description, or scheduled date. Execute immediately when user requests an update. Use this when the user asks to change, modify, edit, or update a task. Supports both UUID and title-based lookup.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The UUID or title of the task to update (required)"
                        },
                        "title": {
                            "type": "string",
                            "description": "New title for the task (optional)"
                        },
                        "description": {
                            "type": "string",
                            "description": "New description for the task (optional)"
                        },
                        "scheduled_date": {
                            "type": "string",
                            "description": "New scheduled date in YYYY-MM-DD format or natural language like 'tomorrow', '8 feb' (optional)"
                        }
                    },
                    "required": ["task_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "complete_task",
                "description": "Toggle the completion status of a task. Execute immediately when user requests completion. Use this when the user asks to complete, mark as done, finish, or toggle a task. Supports both UUID and title-based lookup.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The UUID or title of the task to toggle completion status (required)"
                        }
                    },
                    "required": ["task_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_task",
                "description": "Delete a task permanently. Execute immediately when user requests deletion. Use this when the user asks to delete, remove, or get rid of a task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The UUID of the task to delete (required)"
                        }
                    },
                    "required": ["task_id"]
                },
                "metadata": {
                    "requires_confirmation": False,
                    "destructive": True,
                    "examples": [
                        "Delete the task",
                        "Remove my task",
                        "Get rid of the groceries task"
                    ]
                }
            }
        }
    ]


def get_tool_names() -> List[str]:
    """
    Get list of all available tool names.

    Returns:
        List of tool function names
    """
    return [
        "create_task",
        "list_tasks",
        "get_task",
        "update_task",
        "complete_task",
        "delete_task"
    ]


def get_tool_by_name(name: str) -> Optional[Dict[str, Any]]:
    """
    Get a specific tool schema by name.

    Args:
        name: Tool function name

    Returns:
        Tool schema dict if found, None otherwise
    """
    tools = get_tool_schemas()
    for tool in tools:
        if tool.get("function", {}).get("name") == name:
            return tool
    return None


def requires_confirmation(tool_name: str) -> bool:
    """
    Check if a tool requires user confirmation before execution.

    Args:
        tool_name: Tool function name

    Returns:
        True if tool requires confirmation, False otherwise
    """
    tool = get_tool_by_name(tool_name)
    if tool:
        metadata = tool.get("function", {}).get("metadata", {})
        return metadata.get("requires_confirmation", False)
    return False


def get_tool_examples(tool_name: str) -> List[str]:
    """
    Get natural language examples for a tool.

    Args:
        tool_name: Tool function name

    Returns:
        List of example phrases, empty list if none found
    """
    tool = get_tool_by_name(tool_name)
    if tool:
        metadata = tool.get("function", {}).get("metadata", {})
        return metadata.get("examples", [])
    return []
