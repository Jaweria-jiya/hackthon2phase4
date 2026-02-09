"""Conversation management API router."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from uuid import UUID

from app.database import get_session
from app.auth.dependencies import get_current_user, verify_user_access
from app.schemas.conversation import ConversationListResponse, ConversationDetail
from app.services.conversation_service import conversation_service


router = APIRouter(prefix="/api/{user_id}/conversations", tags=["conversations"])


@router.get("", response_model=ConversationListResponse, status_code=status.HTTP_200_OK)
async def list_conversations(
    user_id: str,
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
    current_user: str = Depends(get_current_user),
    _: None = Depends(verify_user_access)
):
    """
    List all conversations for the authenticated user.

    Returns a paginated list of conversation summaries including:
    - Conversation metadata (id, title, timestamps)
    - Message count
    - Total token usage

    Args:
        user_id: User ID from URL path (must match JWT token)
        limit: Maximum number of conversations to return (default 50, max 100)
        offset: Number of conversations to skip for pagination (default 0)
        session: Database session
        current_user: Authenticated user ID from JWT
        _: User access verification dependency

    Returns:
        ConversationListResponse with conversations and pagination info

    Raises:
        HTTPException 401: Invalid or missing JWT token
        HTTPException 403: User ID mismatch
    """
    # Validate pagination parameters
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be between 1 and 100"
        )

    if offset < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Offset must be non-negative"
        )

    # Convert user_id to UUID
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )

    # Get conversations for user
    return await conversation_service.list_user_conversations(
        session=session,
        user_id=user_uuid,
        limit=limit,
        offset=offset
    )


@router.get("/{conversation_id}", response_model=ConversationDetail, status_code=status.HTTP_200_OK)
async def get_conversation(
    user_id: str,
    conversation_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: str = Depends(get_current_user),
    _: None = Depends(verify_user_access)
):
    """
    Get a specific conversation with full message history.

    Returns detailed conversation information including:
    - Conversation metadata (id, title, model, system_prompt, timestamps)
    - Complete message history in chronological order
    - Token counts for each message

    Args:
        user_id: User ID from URL path (must match JWT token)
        conversation_id: Conversation ID to retrieve
        session: Database session
        current_user: Authenticated user ID from JWT
        _: User access verification dependency

    Returns:
        ConversationDetail with conversation info and messages

    Raises:
        HTTPException 401: Invalid or missing JWT token
        HTTPException 403: User ID mismatch
        HTTPException 404: Conversation not found or access denied
    """
    # Convert user_id to UUID
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )

    # Get conversation detail
    conversation_detail = await conversation_service.get_conversation_detail(
        session=session,
        conversation_id=conversation_id,
        user_id=user_uuid
    )

    if not conversation_detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied"
        )

    return conversation_detail


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    user_id: str,
    conversation_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: str = Depends(get_current_user),
    _: None = Depends(verify_user_access)
):
    """
    Delete a conversation and all its messages.

    This operation:
    - Permanently deletes the conversation
    - Cascades to delete all associated messages
    - Cannot be undone

    Args:
        user_id: User ID from URL path (must match JWT token)
        conversation_id: Conversation ID to delete
        session: Database session
        current_user: Authenticated user ID from JWT
        _: User access verification dependency

    Returns:
        204 No Content on success

    Raises:
        HTTPException 401: Invalid or missing JWT token
        HTTPException 403: User ID mismatch
        HTTPException 404: Conversation not found or access denied
    """
    # Convert user_id to UUID
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )

    # Delete conversation
    deleted = await conversation_service.delete_conversation(
        session=session,
        conversation_id=conversation_id,
        user_id=user_uuid
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied"
        )

    # Return 204 No Content (no response body)
    return None
