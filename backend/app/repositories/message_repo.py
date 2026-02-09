"""Repository for message database operations."""
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List, Optional
from uuid import UUID
import logging
import time

from app.models.message import Message, MessageRole


# Configure logging
logger = logging.getLogger(__name__)


class MessageRepository:
    """Repository for message database operations."""

    @staticmethod
    async def add_message(
        session: AsyncSession,
        conversation_id: UUID,
        role: MessageRole,
        content: str,
        token_count: Optional[int] = None,
        model: Optional[str] = None,
        finish_reason: Optional[str] = None,
        tool_calls: Optional[dict] = None
    ) -> Message:
        """
        Add a message to a conversation.

        CRITICAL: Properly handles async session to prevent MissingGreenlet errors.
        Supports tool_calls metadata for pending confirmations.
        """
        # Get the next sequence number
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.sequence.desc())
            .limit(1)
        )
        result = await session.exec(statement)
        last_message = result.first()
        next_sequence = (last_message.sequence + 1) if last_message else 1

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sequence=next_sequence,
            token_count=token_count,
            model=model,
            finish_reason=finish_reason,
            tool_calls=tool_calls  # Store tool calls metadata
        )
        session.add(message)

        try:
            await session.commit()
            await session.refresh(message)

            # CRITICAL: Access all attributes while session is active
            # This prevents lazy-loading errors later
            _ = message.id
            _ = message.conversation_id
            _ = message.role
            _ = message.content
            _ = message.sequence
            _ = message.token_count
            _ = message.created_at

            return message
        except Exception as e:
            await session.rollback()
            logger.error(f"Failed to add message: {e}")
            raise

    @staticmethod
    async def get_conversation_messages(
        session: AsyncSession,
        conversation_id: UUID,
        limit: Optional[int] = None
    ) -> List[Message]:
        """
        Get all messages for a conversation in chronological order.

        Args:
            session: Database session
            conversation_id: Conversation ID
            limit: Optional limit on number of messages (most recent)

        Returns:
            List of messages ordered by sequence
        """
        start_time = time.time()

        if limit:
            # Get the most recent N messages
            statement = (
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.sequence.desc())
                .limit(limit)
            )
            result = await session.exec(statement)
            messages = list(result.all())
            # Reverse to get chronological order
            messages = list(reversed(messages))
        else:
            # Get all messages
            statement = (
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.sequence.asc())
            )
            result = await session.exec(statement)
            messages = list(result.all())

        query_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        logger.info(f"DB Query: get_conversation_messages completed in {query_time:.2f}ms, returned {len(messages)} rows")

        return messages

    @staticmethod
    def messages_to_openai_format(
        messages: List[Message],
        system_prompt: Optional[str] = None
    ) -> List[dict]:
        """
        Convert database messages to OpenAI API format.

        Args:
            messages: List of Message objects from database
            system_prompt: Optional system prompt to prepend

        Returns:
            List of dicts in OpenAI format: [{"role": "user", "content": "..."}]
        """
        openai_messages = []

        # Add system prompt if provided
        if system_prompt:
            openai_messages.append({
                "role": "system",
                "content": system_prompt
            })

        # Convert messages
        for msg in messages:
            openai_messages.append({
                "role": msg.role.value,
                "content": msg.content
            })

        return openai_messages
