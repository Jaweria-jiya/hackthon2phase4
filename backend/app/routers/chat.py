"""Chat API router for stateless conversation management."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from uuid import UUID
from typing import Optional
import json
import logging

from app.database import get_session
from app.auth.dependencies import get_current_user, verify_user_access
from app.schemas.chat import ChatRequest, ChatResponse, MessageResponse
from app.services.conversation_service import conversation_service
from app.services.message_service import message_service
from app.services.ai_service import openai_service
from app.services.agent_service import agent_service
from app.mcp_tools.registry import get_tool_schemas, requires_confirmation
from app.models.user import User


# Configure logging
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/{user_id}/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def send_chat_message(
    user_id: str,
    request: ChatRequest,
    session: AsyncSession = Depends(get_session),
    current_user: str = Depends(get_current_user),
    _: None = Depends(verify_user_access)
):
    """
    Send a chat message and receive AI response.

    This endpoint implements stateless conversation management:
    1. Validates JWT token and user_id match
    2. Creates new conversation if conversation_id not provided
    3. Saves user message to database BEFORE calling OpenAI (no message loss)
    4. Reconstructs conversation context from database (stateless)
    5. Calls OpenAI API with full context
    6. Saves AI response to database AFTER receiving it
    7. Updates conversation token count
    8. Returns response with conversation_id for continuity

    Args:
        user_id: User ID from URL path (must match JWT token)
        request: ChatRequest with message and optional conversation_id
        session: Database session
        current_user: Authenticated user ID from JWT
        _: User access verification dependency

    Returns:
        ChatResponse with conversation_id, messages, and token usage

    Raises:
        HTTPException 400: Invalid message content
        HTTPException 401: Invalid or missing JWT token
        HTTPException 403: User ID mismatch
        HTTPException 404: Conversation not found
        HTTPException 500: OpenAI API error
    """
    # PRODUCTION DEBUG: Log entry point
    logger.info("=" * 80)
    logger.info(f"[CHAT ROUTER] ENDPOINT ENTERED - user_id={user_id}")
    logger.info(f"[CHAT ROUTER] Current user from JWT: {current_user}")
    logger.info(f"[CHAT ROUTER] Message: {request.message[:50]}...")
    logger.info(f"[CHAT ROUTER] Conversation ID: {request.conversation_id}")
    logger.info("=" * 80)

    # T027: Validate message content (non-empty, max 10,000 characters)
    logger.info(f"Chat request received for user_id={user_id}, conversation_id={request.conversation_id}")

    if not request.message or not request.message.strip():
        logger.warning(f"Empty message content from user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be empty"
        )

    if len(request.message) > 10000:
        logger.warning(f"Message too long from user_id={user_id}, length={len(request.message)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content exceeds maximum length of 10,000 characters"
        )

    # Convert user_id to UUID
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )

    # CRITICAL: Verify user exists in database
    user_check = await session.exec(select(User).where(User.id == user_uuid))
    user_exists = user_check.first()
    logger.info(f"[CHAT ROUTER] User exists in DB: {user_exists is not None}")
    if not user_exists:
        logger.error(f"[CHAT ROUTER] USER NOT FOUND IN DATABASE! user_id={user_id}")
        logger.error(f"[CHAT ROUTER] This will cause foreign key violations when creating tasks!")

    # T022: Automatic conversation creation when conversation_id not provided
    conversation_id: Optional[UUID] = None
    if request.conversation_id:
        logger.info(f"Using existing conversation_id={request.conversation_id} for user_id={user_id}")
        # Verify conversation exists and belongs to user
        conversation = await conversation_service.get_conversation(
            session=session,
            conversation_id=request.conversation_id,
            user_id=user_uuid
        )

        if not conversation:
            logger.warning(f"Conversation not found: conversation_id={request.conversation_id}, user_id={user_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        conversation_id = conversation.id
        model = conversation.model
        # Use agent's system prompt for natural language task management
        system_prompt = agent_service.system_prompt
    else:
        logger.info(f"Creating new conversation for user_id={user_id}")
        # Create new conversation
        conversation = await conversation_service.create_conversation(
            session=session,
            user_id=user_uuid,
            title=None,  # Could be auto-generated from first message
            system_prompt=None,
            model=openai_service.default_model
        )
        conversation_id = conversation.id
        model = conversation.model
        # Use agent's system prompt for natural language task management
        system_prompt = agent_service.system_prompt
        logger.info(f"Created new conversation_id={conversation_id} for user_id={user_id}")

    # T024: Save user message BEFORE OpenAI API call (ensures no message loss)
    logger.info(f"Saving user message to conversation_id={conversation_id}")
    user_message = await message_service.save_user_message(
        session=session,
        conversation_id=conversation_id,
        content=request.message,
        model=model
    )
    logger.info(f"User message saved: message_id={user_message.id}, sequence={user_message.sequence}")

    try:
        # Check for pending confirmation before calling OpenAI
        pending = await agent_service.check_pending_confirmation(
            session=session,
            conversation_id=conversation_id
        )

        if pending:
            logger.info(f"Found pending confirmation for conversation_id={conversation_id}")
            user_response = request.message.strip().lower()

            # Check if user confirmed
            if user_response in ["yes", "confirm", "do it", "sure", "ok", "proceed"]:
                logger.info(f"User confirmed pending action: {pending.get('action')}")

                # Execute the pending tool
                tool_call = pending.get("tool_call", {})
                function_name = tool_call.get("function", {}).get("name")
                function_args = json.loads(tool_call.get("function", {}).get("arguments", "{}"))

                logger.info(f"Executing confirmed tool: {function_name}")
                tool_result = await agent_service.execute_tool(
                    session=session,
                    user_id=user_uuid,
                    function_name=function_name,
                    function_args=function_args
                )

                # Generate confirmation response
                if tool_result.get("success"):
                    assistant_content = f"Done! {tool_result.get('message', 'Action completed successfully.')}"
                else:
                    assistant_content = f"Sorry, I couldn't complete that action: {tool_result.get('error', 'Unknown error')}"

                # Save assistant response
                assistant_message = await message_service.save_assistant_message(
                    session=session,
                    conversation_id=conversation_id,
                    content=assistant_content,
                    model=model,
                    finish_reason="stop"
                )

                logger.info(f"Confirmation completed: {function_name}")

                return ChatResponse(
                    conversation_id=conversation_id,
                    user_message=MessageResponse(
                        id=user_message.id,
                        role=user_message.role.value,
                        content=user_message.content,
                        sequence=user_message.sequence,
                        token_count=user_message.token_count,
                        created_at=user_message.created_at
                    ),
                    assistant_message=MessageResponse(
                        id=assistant_message.id,
                        role=assistant_message.role.value,
                        content=assistant_message.content,
                        sequence=assistant_message.sequence,
                        token_count=assistant_message.token_count,
                        created_at=assistant_message.created_at
                    ),
                    tokens_used=0
                )

            # Check if user cancelled
            elif user_response in ["no", "cancel", "nevermind", "never mind", "stop", "abort"]:
                logger.info(f"User cancelled pending action: {pending.get('action')}")

                assistant_content = "Okay, I've cancelled that action. Is there anything else I can help you with?"

                # Save assistant response
                assistant_message = await message_service.save_assistant_message(
                    session=session,
                    conversation_id=conversation_id,
                    content=assistant_content,
                    model=model,
                    finish_reason="stop"
                )

                logger.info(f"Confirmation cancelled")

                return ChatResponse(
                    conversation_id=conversation_id,
                    user_message=MessageResponse(
                        id=user_message.id,
                        role=user_message.role.value,
                        content=user_message.content,
                        sequence=user_message.sequence,
                        token_count=user_message.token_count,
                        created_at=user_message.created_at
                    ),
                    assistant_message=MessageResponse(
                        id=assistant_message.id,
                        role=assistant_message.role.value,
                        content=assistant_message.content,
                        sequence=assistant_message.sequence,
                        token_count=assistant_message.token_count,
                        created_at=assistant_message.created_at
                    ),
                    tokens_used=0
                )

        # T023: Reconstruct conversation context from database (stateless architecture)
        # Load last 50 messages and convert to OpenAI format
        logger.info(f"Reconstructing conversation context for conversation_id={conversation_id}")
        openai_messages = await message_service.get_conversation_context(
            session=session,
            conversation_id=conversation_id,
            system_prompt=system_prompt,
            message_limit=50
        )
        logger.info(f"Loaded {len(openai_messages)} messages for context")

        # T039: Call OpenAI API with MCP tools enabled
        tools = get_tool_schemas()
        logger.info(f"Calling OpenAI API with model={model}, tools_count={len(tools)}")
        response = await openai_service.create_chat_completion(
            messages=openai_messages,
            model=model,
            temperature=0.7,
            tools=tools
        )

        total_tokens = response.usage.total_tokens
        logger.info(f"OpenAI API call completed: tokens_used={total_tokens}")
        assistant_message_obj = response.choices[0].message

        # Check if AI wants to call tools
        if assistant_message_obj.tool_calls:
            logger.info(f"AI requested {len(assistant_message_obj.tool_calls)} tool calls")
            # AI decided to call one or more tools
            # Add assistant's tool call message to conversation
            # CRITICAL: Handle None content (OpenAI returns None when tool_calls present)
            assistant_content_for_tools = assistant_message_obj.content or ""

            openai_messages.append({
                "role": "assistant",
                "content": assistant_content_for_tools,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message_obj.tool_calls
                ]
            })

            # Execute each tool call
            for tool_call in assistant_message_obj.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                # Check if tool requires confirmation
                if requires_confirmation(function_name):
                    logger.info(f"Tool {function_name} requires confirmation, asking user")

                    # Store pending confirmation in assistant message
                    confirmation_message = await message_service.save_assistant_message(
                        session=session,
                        conversation_id=conversation_id,
                        content="Are you sure you want to do this? This action cannot be undone.",
                        model=model,
                        finish_reason="stop",
                        tool_calls={
                            "pending_confirmation": True,
                            "action": function_name,
                            "tool_call": {
                                "id": tool_call.id,
                                "type": tool_call.type,
                                "function": {
                                    "name": function_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                        }
                    )

                    logger.info(f"Confirmation request saved for {function_name}")

                    return ChatResponse(
                        conversation_id=conversation_id,
                        user_message=MessageResponse(
                            id=user_message.id,
                            role=user_message.role.value,
                            content=user_message.content,
                            sequence=user_message.sequence,
                            token_count=user_message.token_count,
                            created_at=user_message.created_at
                        ),
                        assistant_message=MessageResponse(
                            id=confirmation_message.id,
                            role=confirmation_message.role.value,
                            content=confirmation_message.content,
                            sequence=confirmation_message.sequence,
                            token_count=confirmation_message.token_count,
                            created_at=confirmation_message.created_at
                        ),
                        tokens_used=total_tokens
                    )

                logger.info(f"Executing tool: {function_name} with args: {function_args}")
                logger.info(f"[TOOL EXEC] Session ID: {id(session)}, Session is active: {session.is_active}")

                # Execute the tool using agent service
                tool_result = await agent_service.execute_tool(
                    session=session,
                    user_id=user_uuid,
                    function_name=function_name,
                    function_args=function_args
                )

                logger.info(f"[TOOL EXEC] After execution - Session ID: {id(session)}, Session is active: {session.is_active}")
                logger.info(f"Tool execution completed: {function_name}, success={tool_result.get('success', False)}")

                # CRITICAL: Log the full tool result for debugging
                if not tool_result.get('success'):
                    logger.error(f"[TOOL EXEC] Tool failed: {tool_result.get('error')}")
                else:
                    logger.info(f"[TOOL EXEC] Tool succeeded: {tool_result.get('message')}")

                # Add tool result to messages
                openai_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_result)
                })

            # Make second API call with tool results
            logger.info(f"Making second OpenAI API call with tool results")
            response = await openai_service.create_chat_completion(
                messages=openai_messages,
                model=model,
                temperature=0.7,
                tools=tools
            )

            total_tokens += response.usage.total_tokens
            logger.info(f"Second OpenAI API call completed: additional_tokens={response.usage.total_tokens}, total_tokens={total_tokens}")

        # Extract final response content
        assistant_content = response.choices[0].message.content
        finish_reason = response.choices[0].finish_reason

        # T025: Save AI response AFTER OpenAI API call (ensures consistency)
        logger.info(f"Saving assistant message to conversation_id={conversation_id}")
        assistant_message = await message_service.save_assistant_message(
            session=session,
            conversation_id=conversation_id,
            content=assistant_content,
            model=model,
            finish_reason=finish_reason
        )
        logger.info(f"Assistant message saved: message_id={assistant_message.id}, sequence={assistant_message.sequence}")

        # Update conversation token count
        await conversation_service.update_conversation_tokens(
            session=session,
            conversation_id=conversation_id,
            tokens_used=total_tokens
        )
        logger.info(f"Conversation tokens updated: conversation_id={conversation_id}, tokens_used={total_tokens}")

        # Build response
        logger.info(f"Chat request completed successfully for user_id={user_id}, conversation_id={conversation_id}")
        return ChatResponse(
            conversation_id=conversation_id,
            user_message=MessageResponse(
                id=user_message.id,
                role=user_message.role.value,
                content=user_message.content,
                sequence=user_message.sequence,
                token_count=user_message.token_count,
                created_at=user_message.created_at
            ),
            assistant_message=MessageResponse(
                id=assistant_message.id,
                role=assistant_message.role.value,
                content=assistant_message.content,
                sequence=assistant_message.sequence,
                token_count=assistant_message.token_count,
                created_at=assistant_message.created_at
            ),
            tokens_used=total_tokens
        )

    except Exception as e:
        # If OpenAI call fails, user message is already saved (no data loss)
        # User can retry the request with the same conversation_id
        logger.error(f"Chat request failed for user_id={user_id}, conversation_id={conversation_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate AI response: {str(e)}"
        )
