"""Agent service for natural language task management."""
from typing import Dict, Any, Optional
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
import logging

from app.mcp_tools.task_tools import task_tools
from app.models.message import Message, MessageRole

logger = logging.getLogger(__name__)


class AgentService:
    """Service for AI agent with natural language understanding."""

    def __init__(self):
        """Initialize agent service and load system prompt."""
        self.system_prompt = self._load_system_prompt()
        logger.info("Agent service initialized")

    def _load_system_prompt(self) -> str:
        """
        Load system prompt from file.

        Returns:
            System prompt text

        Raises:
            FileNotFoundError: If system prompt file not found
        """
        try:
            with open("app/prompts/system_prompt.txt", "r", encoding="utf-8") as f:
                prompt = f.read().strip()
                logger.info(f"System prompt loaded successfully ({len(prompt)} characters)")
                return prompt
        except FileNotFoundError:
            logger.error("System prompt file not found at app/prompts/system_prompt.txt")
            # Return default prompt as fallback
            return "You are a helpful task management assistant."
        except Exception as e:
            logger.error(f"Error loading system prompt: {str(e)}")
            return "You are a helpful task management assistant."

    async def check_pending_confirmation(
        self,
        session: AsyncSession,
        conversation_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Check if there's a pending confirmation in the conversation.

        CRITICAL: Checks the tool_calls field in the database Message model,
        not OpenAI's ChatCompletionMessage.

        Args:
            session: Database session
            conversation_id: Conversation ID to check

        Returns:
            Pending confirmation data if exists, None otherwise
        """
        try:
            # Query for the last assistant message with pending confirmation
            # CRITICAL: Use MessageRole.ASSISTANT enum, not string "assistant"
            result = await session.exec(
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .where(Message.role == MessageRole.ASSISTANT)  # Use Python Enum
                .order_by(Message.sequence.desc())
                .limit(1)
            )
            last_message = result.first()

            # Check if message exists and has tool_calls field
            if last_message and last_message.tool_calls:
                # tool_calls is a dict stored in the database
                tool_calls_data = last_message.tool_calls

                # Check if it's a pending confirmation
                if isinstance(tool_calls_data, dict) and tool_calls_data.get("pending_confirmation"):
                    logger.info(f"Found pending confirmation in conversation {conversation_id}")
                    return tool_calls_data

            return None
        except Exception as e:
            logger.error(f"Error checking pending confirmation: {str(e)}")
            await session.rollback()  # Prevent transaction abort cascade
            return None

    async def execute_tool(
        self,
        session: AsyncSession,
        user_id: UUID,
        function_name: str,
        function_args: dict
    ) -> Dict[str, Any]:
        """
        Execute an MCP tool function.

        Args:
            session: Database session
            user_id: User ID for authorization
            function_name: Name of the tool function to execute
            function_args: Arguments to pass to the function

        Returns:
            Tool execution result as dict
        """
        logger.info(f"Executing tool: {function_name} for user {user_id}")

        try:
            if function_name == "create_task":
                return await task_tools.create_task(
                    session=session,
                    user_id=user_id,
                    title=function_args.get("title"),
                    description=function_args.get("description"),
                    scheduled_date=function_args.get("scheduled_date")
                )
            elif function_name == "list_tasks":
                return await task_tools.list_tasks(
                    session=session,
                    user_id=user_id,
                    completed=function_args.get("completed")
                )
            elif function_name == "get_task":
                return await task_tools.get_task(
                    session=session,
                    user_id=user_id,
                    task_id=function_args.get("task_id")
                )
            elif function_name == "update_task":
                return await task_tools.update_task(
                    session=session,
                    user_id=user_id,
                    task_id=function_args.get("task_id"),
                    title=function_args.get("title"),
                    description=function_args.get("description"),
                    scheduled_date=function_args.get("scheduled_date")
                )
            elif function_name == "complete_task":
                return await task_tools.complete_task(
                    session=session,
                    user_id=user_id,
                    task_id=function_args.get("task_id")
                )
            elif function_name == "delete_task":
                return await task_tools.delete_task(
                    session=session,
                    user_id=user_id,
                    task_id=function_args.get("task_id")
                )
            else:
                logger.warning(f"Unknown tool function: {function_name}")
                return {
                    "success": False,
                    "error": f"Unknown tool function: {function_name}"
                }
        except Exception as e:
            logger.error(f"Error executing tool {function_name}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Failed to execute tool: {str(e)}"
            }


# Singleton instance
agent_service = AgentService()
