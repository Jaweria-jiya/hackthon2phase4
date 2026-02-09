"""Message model for individual chat messages."""
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, Text, Index, UniqueConstraint, Enum as SQLEnum, JSON
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, Dict, Any
from enum import Enum


class MessageRole(str, Enum):
    """Message role enum for OpenAI API compatibility."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(SQLModel, table=True):
    """
    Message model for individual chat messages.
    Stores both user and assistant messages in chronological order.
    """
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    conversation_id: UUID = Field(
        foreign_key="conversations.id",
        index=True,
        nullable=False
    )

    # Message content - use native PostgreSQL ENUM
    role: MessageRole = Field(
        sa_column=Column(
            SQLEnum(
                MessageRole,
                name="messagerole",              # PostgreSQL type name
                create_type=False,                # Don't auto-create (migration handles it)
                native_enum=True,                 # Use native PostgreSQL ENUM
                values_callable=lambda x: [e.value for e in x]  # Use enum values
            ),
            nullable=False,
            index=True
        )
    )
    content: str = Field(sa_column=Column(Text, nullable=False))

    # Sequence number for ordering (critical for conversation reconstruction)
    sequence: int = Field(nullable=False, gt=0)

    # Token tracking per message
    token_count: Optional[int] = Field(default=None, ge=0)

    # OpenAI response metadata (for assistant messages)
    model: Optional[str] = Field(default=None, max_length=100)
    finish_reason: Optional[str] = Field(default=None, max_length=50)

    # Tool calls metadata (for assistant messages with tool calls)
    # Stores pending confirmations or tool call data as JSON
    tool_calls: Optional[Dict[str, Any]] = Field(
        default=None,
        sa_column=Column(JSON, nullable=True)
    )

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")

    __table_args__ = (
        Index('idx_messages_conversation_sequence', 'conversation_id', 'sequence'),
        UniqueConstraint('conversation_id', 'sequence', name='uq_conversation_sequence'),
    )

    class Config:
        json_schema_extra = {
            "example": {
                "role": "user",
                "content": "Hello, can you help me manage my tasks?",
                "sequence": 1
            }
        }
