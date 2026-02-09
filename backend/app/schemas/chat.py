"""Pydantic schemas for chat API requests and responses."""
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class ChatRequest(BaseModel):
    """Request schema for sending a chat message."""
    message: str = Field(..., min_length=1, max_length=10000, description="User's chat message")
    conversation_id: Optional[UUID] = Field(None, description="Optional conversation ID to continue existing conversation")
    idempotency_key: Optional[str] = Field(None, max_length=255, description="Optional idempotency key to prevent duplicate submissions")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Hello, can you help me manage my tasks?",
                "conversation_id": None,
                "idempotency_key": None
            }
        }


class MessageResponse(BaseModel):
    """Response schema for a single message."""
    id: UUID
    role: str
    content: str
    sequence: int
    token_count: Optional[int] = None
    created_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "role": "user",
                "content": "Hello, can you help me manage my tasks?",
                "sequence": 1,
                "token_count": 15,
                "created_at": "2026-02-06T10:30:00Z"
            }
        }


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    conversation_id: UUID
    user_message: MessageResponse
    assistant_message: MessageResponse
    tokens_used: int

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "user_message": {
                    "id": "660e8400-e29b-41d4-a716-446655440001",
                    "role": "user",
                    "content": "Hello, can you help me manage my tasks?",
                    "sequence": 1,
                    "token_count": 15,
                    "created_at": "2026-02-06T10:30:00Z"
                },
                "assistant_message": {
                    "id": "770e8400-e29b-41d4-a716-446655440002",
                    "role": "assistant",
                    "content": "Of course! I can help you create, view, complete, and delete tasks.",
                    "sequence": 2,
                    "token_count": 25,
                    "created_at": "2026-02-06T10:30:02Z"
                },
                "tokens_used": 150
            }
        }
