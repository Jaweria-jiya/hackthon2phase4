"""Business logic for message management."""
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List, Optional, Dict
from uuid import UUID
from app.repositories.message_repo import MessageRepository
from app.models.message import Message, MessageRole
from app.services.ai_service import openai_service


class MessageService:
    """Service for message business logic."""

    def __init__(self):
        self.message_repo = MessageRepository()

    async def save_user_message(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        content: str,
        model: str = "gpt-4-turbo-preview"
    ) -> Message:
        """
        Save a user message to the database.

        Args:
            session: Database session
            conversation_id: Conversation ID
            content: Message content
            model: Model used for token counting

        Returns:
            Created message
        """
        # Count tokens for the user message
        token_count = openai_service.count_tokens(content, model)

        return await self.message_repo.add_message(
            session=session,
            conversation_id=conversation_id,
            role=MessageRole.USER,
            content=content,
            token_count=token_count,
            model=model
        )

    async def save_assistant_message(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        content: str,
        model: str = "gpt-4-turbo-preview",
        finish_reason: Optional[str] = None,
        tool_calls: Optional[Dict] = None
    ) -> Message:
        """
        Save an assistant message to the database.

        CRITICAL: Handles empty content for tool_calls messages (OpenAI pattern).

        Args:
            session: Database session
            conversation_id: Conversation ID
            content: Message content (can be empty string for tool_calls)
            model: Model used for generation
            finish_reason: Reason the generation stopped (stop, length, tool_calls, etc.)
            tool_calls: Optional tool calls metadata (for pending confirmations)

        Returns:
            Created message
        """
        # Ensure content is always a string
        if content is None:
            content = ""
        elif not isinstance(content, str):
            import json
            content = json.dumps(content)

        # Count tokens for the assistant message
        # CRITICAL: For tool_calls messages, count the tool_calls JSON if content is empty
        if finish_reason == "tool_calls" and tool_calls and not content:
            import json
            # Count tokens for the tool_calls JSON representation
            tool_calls_str = json.dumps(tool_calls)
            token_count = openai_service.count_tokens(tool_calls_str, model)
        else:
            # Normal content token counting
            token_count = openai_service.count_tokens(content, model) if content else 0

        return await self.message_repo.add_message(
            session=session,
            conversation_id=conversation_id,
            role=MessageRole.ASSISTANT,
            content=content,
            token_count=token_count,
            model=model,
            finish_reason=finish_reason,
            tool_calls=tool_calls
        )

    async def get_conversation_messages(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        limit: Optional[int] = None
    ) -> List[Message]:
        """
        Get messages for a conversation.

        Args:
            session: Database session
            conversation_id: Conversation ID
            limit: Optional limit on number of messages (most recent)

        Returns:
            List of messages in chronological order
        """
        return await self.message_repo.get_conversation_messages(
            session=session,
            conversation_id=conversation_id,
            limit=limit
        )

    async def get_conversation_context(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        system_prompt: Optional[str] = None,
        message_limit: int = 50
    ) -> List[Dict[str, str]]:
        """
        Get conversation context in OpenAI format for API calls.

        This reconstructs the conversation state from the database,
        implementing the stateless architecture pattern.

        Args:
            session: Database session
            conversation_id: Conversation ID
            system_prompt: Optional system prompt to prepend
            message_limit: Maximum number of messages to load (default 50)

        Returns:
            List of messages in OpenAI format: [{"role": "user", "content": "..."}]
        """
        # Load recent messages from database
        messages = await self.message_repo.get_conversation_messages(
            session=session,
            conversation_id=conversation_id,
            limit=message_limit
        )

        # Convert to OpenAI format
        return self.message_repo.messages_to_openai_format(
            messages=messages,
            system_prompt=system_prompt
        )

    def calculate_total_tokens(self, messages: List[Message]) -> int:
        """
        Calculate total token count for a list of messages.

        Args:
            messages: List of Message objects

        Returns:
            Total token count
        """
        return sum(msg.token_count or 0 for msg in messages)


# Singleton instance
message_service = MessageService()
