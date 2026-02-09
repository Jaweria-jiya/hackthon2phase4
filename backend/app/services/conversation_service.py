"""Business logic for conversation management."""
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Optional, List
from uuid import UUID
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.models.conversation import Conversation
from app.schemas.conversation import (
    ConversationSummary,
    ConversationListResponse,
    ConversationDetail,
    ConversationInfo,
    MessageDetail
)


class ConversationService:
    """Service for conversation business logic."""

    def __init__(self):
        self.conversation_repo = ConversationRepository()
        self.message_repo = MessageRepository()

    async def create_conversation(
        self,
        session: AsyncSession,
        user_id: UUID,
        title: Optional[str] = None,
        system_prompt: Optional[str] = None,
        model: str = "gpt-4-turbo-preview"
    ) -> Conversation:
        """
        Create a new conversation for a user.

        Args:
            session: Database session
            user_id: User ID
            title: Optional conversation title
            system_prompt: Optional system prompt for AI behavior
            model: Model to use for this conversation

        Returns:
            Created conversation
        """
        return await self.conversation_repo.create_conversation(
            session=session,
            user_id=user_id,
            title=title,
            system_prompt=system_prompt,
            model=model
        )

    async def get_conversation(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> Optional[Conversation]:
        """
        Get a conversation by ID, ensuring it belongs to the user.

        Args:
            session: Database session
            conversation_id: Conversation ID
            user_id: User ID for authorization

        Returns:
            Conversation if found and authorized, None otherwise
        """
        return await self.conversation_repo.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

    async def list_user_conversations(
        self,
        session: AsyncSession,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0
    ) -> ConversationListResponse:
        """
        List all conversations for a user with pagination.

        Args:
            session: Database session
            user_id: User ID
            limit: Maximum number of conversations to return
            offset: Number of conversations to skip

        Returns:
            ConversationListResponse with conversations and pagination info
        """
        conversations = await self.conversation_repo.get_user_conversations(
            session=session,
            user_id=user_id,
            limit=limit,
            offset=offset
        )

        # Build summaries with message counts
        summaries = []
        for conv in conversations:
            messages = await self.message_repo.get_conversation_messages(
                session=session,
                conversation_id=conv.id
            )

            summaries.append(ConversationSummary(
                id=conv.id,
                title=conv.title,
                message_count=len(messages),
                total_tokens=conv.total_tokens,
                created_at=conv.created_at,
                updated_at=conv.updated_at
            ))

        return ConversationListResponse(
            conversations=summaries,
            total=len(summaries),
            limit=limit,
            offset=offset
        )

    async def get_conversation_detail(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> Optional[ConversationDetail]:
        """
        Get detailed conversation with full message history.

        Args:
            session: Database session
            conversation_id: Conversation ID
            user_id: User ID for authorization

        Returns:
            ConversationDetail if found and authorized, None otherwise
        """
        conversation = await self.conversation_repo.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

        if not conversation:
            return None

        messages = await self.message_repo.get_conversation_messages(
            session=session,
            conversation_id=conversation_id
        )

        # Convert to response schemas
        conversation_info = ConversationInfo(
            id=conversation.id,
            title=conversation.title,
            model=conversation.model,
            system_prompt=conversation.system_prompt,
            total_tokens=conversation.total_tokens,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at
        )

        message_details = [
            MessageDetail(
                id=msg.id,
                role=msg.role.value,
                content=msg.content,
                sequence=msg.sequence,
                token_count=msg.token_count,
                created_at=msg.created_at
            )
            for msg in messages
        ]

        return ConversationDetail(
            conversation=conversation_info,
            messages=message_details
        )

    async def delete_conversation(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> bool:
        """
        Delete a conversation and all its messages.

        Args:
            session: Database session
            conversation_id: Conversation ID
            user_id: User ID for authorization

        Returns:
            True if deleted, False if not found or unauthorized
        """
        return await self.conversation_repo.delete_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

    async def update_conversation_tokens(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        tokens_used: int
    ):
        """
        Update the total token count for a conversation.

        Args:
            session: Database session
            conversation_id: Conversation ID
            tokens_used: Number of tokens to add to total
        """
        await self.conversation_repo.update_conversation_tokens(
            session=session,
            conversation_id=conversation_id,
            tokens_used=tokens_used
        )


# Singleton instance
conversation_service = ConversationService()
