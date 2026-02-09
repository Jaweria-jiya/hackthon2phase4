"""MCP Server for Task Management Tools.

This server exposes task management functionality via the Model Context Protocol (MCP).
It can be used by any MCP-compatible client (Claude Desktop, IDEs, etc.).
"""
import asyncio
import sys
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from mcp_server.tools.task_tools import (
    add_task,
    list_tasks,
    update_task,
    delete_task,
    complete_task
)


# Create MCP server instance
app = Server("task-management-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """
    List all available tools.

    Returns:
        List of Tool objects with schemas
    """
    return [
        Tool(
            name="add_task",
            description="Create a new task for the user. Use this when the user wants to add, create, or make a new task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID format)"
                    },
                    "title": {
                        "type": "string",
                        "description": "Task title (required)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Task description (optional)"
                    },
                    "scheduled_date": {
                        "type": "string",
                        "description": "Scheduled date in YYYY-MM-DD format (optional)"
                    }
                },
                "required": ["user_id", "title"]
            }
        ),
        Tool(
            name="list_tasks",
            description="List all tasks for the user. Use this when the user wants to see, show, list, or view their tasks.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID format)"
                    },
                    "completed": {
                        "type": "boolean",
                        "description": "Filter by completion status. True for completed tasks, false for incomplete tasks, omit for all tasks (optional)"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="update_task",
            description="Update an existing task. Use this when the user wants to modify, change, or edit a task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID format)"
                    },
                    "task_id": {
                        "type": "string",
                        "description": "Task ID (UUID format)"
                    },
                    "title": {
                        "type": "string",
                        "description": "New task title (optional)"
                    },
                    "description": {
                        "type": "string",
                        "description": "New task description (optional)"
                    },
                    "scheduled_date": {
                        "type": "string",
                        "description": "New scheduled date in YYYY-MM-DD format (optional)"
                    }
                },
                "required": ["user_id", "task_id"]
            }
        ),
        Tool(
            name="delete_task",
            description="Delete a task permanently. Use this when the user wants to delete, remove, or get rid of a task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID format)"
                    },
                    "task_id": {
                        "type": "string",
                        "description": "Task ID (UUID format)"
                    }
                },
                "required": ["user_id", "task_id"]
            }
        ),
        Tool(
            name="complete_task",
            description="Toggle the completion status of a task. Use this when the user wants to complete, mark as done, finish, or toggle a task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID (UUID format)"
                    },
                    "task_id": {
                        "type": "string",
                        "description": "Task ID (UUID format)"
                    }
                },
                "required": ["user_id", "task_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Execute a tool with the given arguments.

    Args:
        name: Tool name
        arguments: Tool arguments

    Returns:
        List of TextContent with the result
    """
    try:
        # Route to appropriate tool function
        if name == "add_task":
            result = await add_task(
                user_id=arguments["user_id"],
                title=arguments["title"],
                description=arguments.get("description"),
                scheduled_date=arguments.get("scheduled_date")
            )
        elif name == "list_tasks":
            result = await list_tasks(
                user_id=arguments["user_id"],
                completed=arguments.get("completed")
            )
        elif name == "update_task":
            result = await update_task(
                user_id=arguments["user_id"],
                task_id=arguments["task_id"],
                title=arguments.get("title"),
                description=arguments.get("description"),
                scheduled_date=arguments.get("scheduled_date")
            )
        elif name == "delete_task":
            result = await delete_task(
                user_id=arguments["user_id"],
                task_id=arguments["task_id"]
            )
        elif name == "complete_task":
            result = await complete_task(
                user_id=arguments["user_id"],
                task_id=arguments["task_id"]
            )
        else:
            result = {
                "success": False,
                "error": f"Unknown tool: {name}"
            }

        # Format result as human-readable text
        if result.get("success"):
            if "tasks" in result:
                # List tasks result
                tasks = result["tasks"]
                if not tasks:
                    text = "No tasks found."
                else:
                    text = f"Found {len(tasks)} task(s):\n\n"
                    for task in tasks:
                        status = "✓" if task["completed"] else "○"
                        text += f"{status} {task['title']}\n"
                        if task.get("description"):
                            text += f"  Description: {task['description']}\n"
                        if task.get("scheduled_date"):
                            text += f"  Scheduled: {task['scheduled_date']}\n"
                        text += f"  ID: {task['id']}\n\n"
            elif "task" in result:
                # Single task result
                task = result["task"]
                status = "✓" if task["completed"] else "○"
                text = f"{status} {task['title']}\n"
                if task.get("description"):
                    text += f"Description: {task['description']}\n"
                if task.get("scheduled_date"):
                    text += f"Scheduled: {task['scheduled_date']}\n"
                text += f"ID: {task['id']}\n"
                if result.get("message"):
                    text += f"\n{result['message']}"
            elif "message" in result:
                # Simple message result
                text = result["message"]
            else:
                text = "Operation completed successfully."
        else:
            # Error result
            text = f"Error: {result.get('error', 'Unknown error')}"

        return [TextContent(type="text", text=text)]

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error executing tool '{name}': {str(e)}"
        )]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
