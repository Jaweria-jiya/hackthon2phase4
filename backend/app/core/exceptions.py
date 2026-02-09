"""Custom exception classes for the application."""


class OpenAIServiceError(Exception):
    """Exception raised when OpenAI API calls fail."""

    def __init__(self, message: str, original_error: Exception = None):
        self.message = message
        self.original_error = original_error
        super().__init__(self.message)


class DatabaseError(Exception):
    """Exception raised when database operations fail."""

    def __init__(self, message: str, original_error: Exception = None):
        self.message = message
        self.original_error = original_error
        super().__init__(self.message)


class ValidationError(Exception):
    """Exception raised when input validation fails."""

    def __init__(self, message: str, field: str = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


class ConversationNotFoundError(Exception):
    """Exception raised when a conversation is not found or access is denied."""

    def __init__(self, conversation_id: str):
        self.conversation_id = conversation_id
        self.message = f"Conversation not found or access denied: {conversation_id}"
        super().__init__(self.message)


class RateLimitExceededError(Exception):
    """Exception raised when API rate limits are exceeded."""

    def __init__(self, message: str = "Rate limit exceeded. Please try again later."):
        self.message = message
        super().__init__(self.message)


class TimeoutError(Exception):
    """Exception raised when operations timeout."""

    def __init__(self, message: str = "Operation timed out"):
        self.message = message
        super().__init__(self.message)
