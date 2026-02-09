"""Conversation model for chat sessions."""
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, Text, Index
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List


class Conversation(SQLModel, table=True):
    """
    Conversation model for chat sessions.
    Each conversation belongs to a user and contains multiple messages.
    """
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    user_id: UUID = Field(foreign_key="users.id", index=True, nullable=False)

    # Conversation metadata
    title: Optional[str] = Field(default=None, max_length=500)
    model: str = Field(default="gpt-4", max_length=100)
    system_prompt: Optional[str] = Field(default=None, sa_column=Column(Text))

    # Token tracking for cost management
    total_tokens: int = Field(default=0, ge=0)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation")

    __table_args__ = (
        Index('idx_conversations_user_created', 'user_id', 'created_at'),
        Index('idx_conversations_user_updated', 'user_id', 'updated_at'),
    )

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Task Management Help",
                "model": "gpt-4-turbo-preview",
                "system_prompt": "You are a helpful task management assistant."
            }
        }
