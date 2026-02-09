"""OpenAI service for AI chat completions with token management."""
from openai import AsyncOpenAI, OpenAIError, APIError, RateLimitError, APIConnectionError, APITimeoutError
from typing import List, Dict, Optional
import tiktoken
from app.config import settings
from app.core.exceptions import OpenAIServiceError, RateLimitExceededError, TimeoutError as AppTimeoutError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)


class OpenAIService:
    """
    Service for OpenAI API interactions with conversation reconstruction.
    Handles token counting, context window management, and error handling.
    """

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.default_model = settings.OPENAI_DEFAULT_MODEL

        # Context window limits (tokens)
        self.model_limits = {
            "gpt-4": 8192,
            "gpt-4-turbo-preview": 128000,
            "gpt-4-turbo": 128000,
            "gpt-3.5-turbo": 16385,
            "gpt-3.5-turbo-16k": 16385,
        }

        # Reserve tokens for response
        self.response_token_reserve = 1000

    def count_tokens(self, text: str, model: str = "gpt-4") -> int:
        """
        Count tokens in text using tiktoken.

        Args:
            text: Text to count tokens for
            model: Model name to use appropriate encoding

        Returns:
            Number of tokens
        """
        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            # Fallback to cl100k_base for unknown models
            encoding = tiktoken.get_encoding("cl100k_base")

        return len(encoding.encode(text))

    def count_messages_tokens(self, messages: List[Dict], model: str = "gpt-4") -> int:
        """
        Count tokens for a list of messages.

        OpenAI's token counting includes:
        - Message content tokens
        - Role tokens
        - Formatting tokens (varies by model)
        - Tool calls and function arguments

        CRITICAL: Handles non-string values (tool_calls, tool_call_id, etc.)

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name

        Returns:
            Total token count
        """
        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            encoding = tiktoken.get_encoding("cl100k_base")

        # Token overhead per message (approximate)
        # GPT-4: every message follows <|start|>{role/name}\n{content}<|end|>\n
        tokens_per_message = 3
        tokens_per_name = 1

        num_tokens = 0
        for message in messages:
            num_tokens += tokens_per_message
            for key, value in message.items():
                # CRITICAL: Handle non-string values
                if isinstance(value, str):
                    # String values - encode directly
                    num_tokens += len(encoding.encode(value))
                elif isinstance(value, (list, dict)):
                    # Complex values (tool_calls, etc.) - serialize to JSON first
                    import json
                    json_str = json.dumps(value)
                    num_tokens += len(encoding.encode(json_str))
                elif value is None:
                    # None values - skip
                    continue
                else:
                    # Other types - convert to string
                    num_tokens += len(encoding.encode(str(value)))

                if key == "name":
                    num_tokens += tokens_per_name

        # Every reply is primed with <|start|>assistant<|message|>
        num_tokens += 3

        return num_tokens

    def truncate_messages_to_fit(
        self,
        messages: List[Dict],
        model: str,
        max_tokens: Optional[int] = None
    ) -> List[Dict]:
        """
        Truncate message history to fit within context window.

        Strategy:
        1. Always keep system message (if present)
        2. Always keep the most recent user message
        3. Remove oldest messages until we fit

        CRITICAL: Handles messages with tool_calls and complex structures.

        Args:
            messages: List of messages (can include tool_calls, tool results, etc.)
            model: Model name
            max_tokens: Maximum tokens (defaults to model limit - response reserve)

        Returns:
            Truncated message list
        """
        if max_tokens is None:
            model_limit = self.model_limits.get(model, 8192)
            max_tokens = model_limit - self.response_token_reserve

        # Separate system message from conversation
        system_message = None
        conversation_messages = messages

        if messages and messages[0].get("role") == "system":
            system_message = messages[0]
            conversation_messages = messages[1:]

        # Always keep the last user message
        if not conversation_messages:
            return [system_message] if system_message else []

        # Build from most recent backwards
        result = []
        current_tokens = 0

        # Count system message tokens
        if system_message:
            current_tokens += self.count_messages_tokens([system_message], model)

        # Add messages from newest to oldest
        for message in reversed(conversation_messages):
            message_tokens = self.count_messages_tokens([message], model)

            if current_tokens + message_tokens <= max_tokens:
                result.insert(0, message)
                current_tokens += message_tokens
            else:
                # Stop adding older messages
                break

        # Reconstruct with system message first
        if system_message:
            result.insert(0, system_message)

        return result

    @retry(
        retry=retry_if_exception_type((RateLimitError, APIConnectionError)),
        wait=wait_exponential(multiplier=1, min=2, max=60),
        stop=stop_after_attempt(settings.OPENAI_MAX_RETRIES)
    )
    async def create_chat_completion(
        self,
        messages: List[Dict],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        tools: Optional[List[Dict]] = None,
        **kwargs
    ):
        """
        Create a chat completion with automatic retry on rate limits.

        CRITICAL: Supports tool calls and complex message structures.

        Args:
            messages: List of message dicts (can include tool_calls, tool results, etc.)
            model: Model to use (defaults to gpt-4-turbo-preview)
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response
            tools: Optional list of tool definitions for function calling
            **kwargs: Additional OpenAI API parameters

        Returns:
            OpenAI API response object

        Raises:
            OpenAIServiceError: On API errors after retries
            RateLimitExceededError: When rate limits are exceeded after retries
            AppTimeoutError: When API calls timeout
        """
        if model is None:
            model = self.default_model

        try:
            # Truncate messages to fit context window
            truncated_messages = self.truncate_messages_to_fit(messages, model)

            # Build API call parameters
            api_params = {
                "model": model,
                "messages": truncated_messages,
                "temperature": temperature,
                "timeout": settings.OPENAI_TIMEOUT,
            }

            # Add optional parameters
            if max_tokens:
                api_params["max_tokens"] = max_tokens
            if tools:
                api_params["tools"] = tools

            # Merge any additional kwargs
            api_params.update(kwargs)

            response = await self.client.chat.completions.create(**api_params)

            return response

        except RateLimitError as e:
            # After all retries exhausted
            raise RateLimitExceededError(
                f"OpenAI rate limit exceeded after {settings.OPENAI_MAX_RETRIES} retries. "
                "Please try again in a few moments."
            )
        except APITimeoutError as e:
            # API call timed out
            raise AppTimeoutError(
                f"OpenAI API request timed out after {settings.OPENAI_TIMEOUT} seconds. "
                "Please try again."
            )
        except APIConnectionError as e:
            # Connection error after retries
            raise OpenAIServiceError(
                "Unable to connect to OpenAI API. Please check your internet connection and try again.",
                original_error=e
            )
        except APIError as e:
            # General API errors (invalid request, model not found, etc.)
            error_message = str(e)
            if "model" in error_message.lower():
                raise OpenAIServiceError(
                    f"Invalid model specified: {model}. Please contact support.",
                    original_error=e
                )
            else:
                raise OpenAIServiceError(
                    f"OpenAI API error: {error_message}",
                    original_error=e
                )
        except Exception as e:
            # Catch-all for unexpected errors
            raise OpenAIServiceError(
                f"Unexpected error during AI completion: {str(e)}",
                original_error=e
            )


# Singleton instance
openai_service = OpenAIService()
