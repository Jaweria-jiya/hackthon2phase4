"""Repository for conversation database operations."""
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List, Optional
from uuid import UUID
from datetime import datetime
import logging
import time

from app.models.conversation import Conversation
from app.models.message import Message


# Configure logging
logger = logging.getLogger(__name__)


class ConversationRepository:
    """Repository for conversation and message database operations."""

    @staticmethod
    async def create_conversation(
        session: AsyncSession,
        user_id: UUID,
        title: Optional[str] = None,
        system_prompt: Optional[str] = None,
        model: str = "gpt-4-turbo-preview"
    ) -> Conversation:
        """
        Create a new conversation.

        CRITICAL: Properly handles async session to prevent MissingGreenlet errors.
        """
        conversation = Conversation(
            user_id=user_id,
            title=title,
            system_prompt=system_prompt,
            model=model
        )
        session.add(conversation)

        try:
            await session.commit()
            await session.refresh(conversation)

            # CRITICAL: Access all attributes while session is active
            # This prevents lazy-loading errors later
            _ = conversation.id
            _ = conversation.user_id
            _ = conversation.title
            _ = conversation.model
            _ = conversation.system_prompt
            _ = conversation.total_tokens
            _ = conversation.created_at
            _ = conversation.updated_at

            return conversation
        except Exception as e:
            await session.rollback()
            logger.error(f"Failed to create conversation: {e}")
            raise

    @staticmethod
    async def get_conversation(
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> Optional[Conversation]:
        """Get a conversation by ID, ensuring it belongs to the user."""
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        result = await session.exec(statement)
        return result.first()

    @staticmethod
    async def get_user_conversations(
        session: AsyncSession,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0
    ) -> List[Conversation]:
        """Get all conversations for a user."""
        start_time = time.time()
        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await session.exec(statement)
        conversations = list(result.all())

        query_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        logger.info(f"DB Query: get_user_conversations completed in {query_time:.2f}ms, returned {len(conversations)} rows")

        return conversations

    @staticmethod
    async def update_conversation_tokens(
        session: AsyncSession,
        conversation_id: UUID,
        tokens_used: int
    ):
        """Update total token count for a conversation."""
        statement = select(Conversation).where(Conversation.id == conversation_id)
        result = await session.exec(statement)
        conversation = result.first()

        if conversation:
            conversation.total_tokens += tokens_used
            from datetime import datetime
            conversation.updated_at = datetime.utcnow()
            session.add(conversation)
            await session.commit()

    @staticmethod
    async def delete_conversation(
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> bool:
        """Delete a conversation (cascade will delete messages)."""
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        result = await session.exec(statement)
        conversation = result.first()

        if conversation:
            await session.delete(conversation)
            await session.commit()
            return True
        return False
