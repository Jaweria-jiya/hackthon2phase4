"""Pydantic schemas for conversation management."""
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, List


class ConversationSummary(BaseModel):
    """Summary schema for listing conversations."""
    id: UUID
    title: Optional[str] = None
    message_count: int
    total_tokens: int
    created_at: datetime
    updated_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Task Management Help",
                "message_count": 12,
                "total_tokens": 1500,
                "created_at": "2026-02-05T14:20:00Z",
                "updated_at": "2026-02-06T10:30:00Z"
            }
        }


class ConversationListResponse(BaseModel):
    """Response schema for listing conversations."""
    conversations: List[ConversationSummary]
    total: int
    limit: int
    offset: int

    class Config:
        json_schema_extra = {
            "example": {
                "conversations": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "title": "Task Management Help",
                        "message_count": 12,
                        "total_tokens": 1500,
                        "created_at": "2026-02-05T14:20:00Z",
                        "updated_at": "2026-02-06T10:30:00Z"
                    }
                ],
                "total": 1,
                "limit": 50,
                "offset": 0
            }
        }


class MessageDetail(BaseModel):
    """Detailed message schema for conversation history."""
    id: UUID
    role: str
    content: str
    sequence: int
    token_count: Optional[int] = None
    created_at: datetime


class ConversationInfo(BaseModel):
    """Conversation information schema."""
    id: UUID
    title: Optional[str] = None
    model: str
    system_prompt: Optional[str] = None
    total_tokens: int
    created_at: datetime
    updated_at: datetime


class ConversationDetail(BaseModel):
    """Detailed schema for a single conversation with messages."""
    conversation: ConversationInfo
    messages: List[MessageDetail]

    class Config:
        json_schema_extra = {
            "example": {
                "conversation": {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "title": "Task Management Help",
                    "model": "gpt-4-turbo-preview",
                    "system_prompt": None,
                    "total_tokens": 1500,
                    "created_at": "2026-02-05T14:20:00Z",
                    "updated_at": "2026-02-06T10:30:00Z"
                },
                "messages": [
                    {
                        "id": "660e8400-e29b-41d4-a716-446655440001",
                        "role": "user",
                        "content": "Hello, can you help me manage my tasks?",
                        "sequence": 1,
                        "token_count": 15,
                        "created_at": "2026-02-05T14:20:00Z"
                    }
                ]
            }
        }
