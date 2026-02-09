"""Structured error response models."""
from pydantic import BaseModel
from typing import Optional


class ErrorResponse(BaseModel):
    """Standard error response format."""
    error: str
    detail: str
    field: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "detail": "Message content cannot be empty",
                "field": "message"
            }
        }
