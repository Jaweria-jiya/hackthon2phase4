"""Unit tests for agent service."""
import pytest
from unittest.mock import Mock, patch, mock_open, AsyncMock
from uuid import UUID
import json

from app.services.agent_service import AgentService, agent_service
from tests.fixtures.agent_fixtures import (
    MOCK_CREATE_TASK_RESULT,
    MOCK_LIST_TASKS_RESULT,
    MOCK_COMPLETE_TASK_RESULT,
    MOCK_DELETE_TASK_RESULT,
    TEST_USER_ID,
    TEST_CONVERSATION_ID,
    TEST_TASK_ID,
)


class TestAgentServiceInit:
    """Test agent service initialization."""

    def test_init_loads_system_prompt(self):
        """Test that agent service loads system prompt on initialization."""
        with patch("builtins.open", mock_open(read_data="Test system prompt")):
            service = AgentService()
            assert service.system_prompt == "Test system prompt"

    def test_init_handles_missing_file(self):
        """Test that agent service handles missing system prompt file."""
        with patch("builtins.open", side_effect=FileNotFoundError):
            service = AgentService()
            assert service.system_prompt == "You are a helpful task management assistant."

    def test_init_handles_read_error(self):
        """Test that agent service handles system prompt read errors."""
        with patch("builtins.open", side_effect=Exception("Read error")):
            service = AgentService()
            assert service.system_prompt == "You are a helpful task management assistant."


class TestLoadSystemPrompt:
    """Test system prompt loading."""

    def test_load_system_prompt_success(self):
        """Test successful system prompt loading."""
        prompt_content = "You are a helpful task management assistant.\nAvailable Tools:\n- create_task"
        with patch("builtins.open", mock_open(read_data=prompt_content)):
            service = AgentService()
            assert service.system_prompt == prompt_content

    def test_load_system_prompt_strips_whitespace(self):
        """Test that system prompt loading strips leading/trailing whitespace."""
        prompt_content = "  \n  Test prompt  \n  "
        with patch("builtins.open", mock_open(read_data=prompt_content)):
            service = AgentService()
            assert service.system_prompt == "Test prompt"

    def test_load_system_prompt_file_not_found(self):
        """Test system prompt loading when file not found."""
        with patch("builtins.open", side_effect=FileNotFoundError):
            service = AgentService()
            assert service.system_prompt == "You are a helpful task management assistant."

    def test_load_system_prompt_permission_error(self):
        """Test system prompt loading when permission denied."""
        with patch("builtins.open", side_effect=PermissionError):
            service = AgentService()
            assert service.system_prompt == "You are a helpful task management assistant."


class TestCheckPendingConfirmation:
    """Test pending confirmation checking."""

    @pytest.mark.asyncio
    async def test_check_pending_confirmation_found(self):
        """Test finding a pending confirmation."""
        # Mock message with pending confirmation
        mock_message = Mock()
        mock_message.role = "assistant"
        mock_message.tool_calls = {
            "pending_confirmation": True,
            "action": "delete_task",
            "tool_call": {
                "id": "call_xyz789",
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "arguments": '{"task_id": "550e8400-e29b-41d4-a716-446655440000"}'
                }
            }
        }

        # Mock database query
        mock_result = Mock()
        mock_result.first.return_value = mock_message

        mock_session = AsyncMock()
        mock_session.exec = AsyncMock(return_value=mock_result)

        service = AgentService()
        result = await service.check_pending_confirmation(mock_session, TEST_CONVERSATION_ID)

        assert result is not None
        assert result["pending_confirmation"] is True
        assert result["action"] == "delete_task"

    @pytest.mark.asyncio
    async def test_check_pending_confirmation_not_found(self):
        """Test when no pending confirmation exists."""
        # Mock message without pending confirmation
        mock_message = Mock()
        mock_message.role = "assistant"
        mock_message.tool_calls = None

        mock_result = Mock()
        mock_result.first.return_value = mock_message

        mock_session = AsyncMock()
        mock_session.exec = AsyncMock(return_value=mock_result)

        service = AgentService()
        result = await service.check_pending_confirmation(mock_session, TEST_CONVERSATION_ID)

        assert result is None

    @pytest.mark.asyncio
    async def test_check_pending_confirmation_no_messages(self):
        """Test when no messages exist in conversation."""
        mock_result = Mock()
        mock_result.first.return_value = None

        mock_session = AsyncMock()
        mock_session.exec = AsyncMock(return_value=mock_result)

        service = AgentService()
        result = await service.check_pending_confirmation(mock_session, TEST_CONVERSATION_ID)

        assert result is None

    @pytest.mark.asyncio
    async def test_check_pending_confirmation_database_error(self):
        """Test handling of database errors."""
        mock_session = AsyncMock()
        mock_session.exec = AsyncMock(side_effect=Exception("Database error"))

        service = AgentService()
        result = await service.check_pending_confirmation(mock_session, TEST_CONVERSATION_ID)

        assert result is None


class TestExecuteTool:
    """Test tool execution routing."""

    @pytest.mark.asyncio
    async def test_execute_create_task(self):
        """Test executing create_task tool."""
        mock_session = AsyncMock()

        with patch("app.services.agent_service.task_tools.create_task",
                   new_callable=AsyncMock,
                   return_value=MOCK_CREATE_TASK_RESULT):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="create_task",
                function_args={"title": "buy groceries", "description": "milk, eggs, bread"}
            )

            assert result["success"] is True
            assert result["task"]["title"] == "buy groceries"

    @pytest.mark.asyncio
    async def test_execute_list_tasks(self):
        """Test executing list_tasks tool."""
        mock_session = AsyncMock()

        with patch("app.services.agent_service.task_tools.list_tasks",
                   new_callable=AsyncMock,
                   return_value=MOCK_LIST_TASKS_RESULT):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="list_tasks",
                function_args={}
            )

            assert result["success"] is True
            assert result["count"] == 2
            assert len(result["tasks"]) == 2

    @pytest.mark.asyncio
    async def test_execute_list_tasks_with_filter(self):
        """Test executing list_tasks tool with completed filter."""
        mock_session = AsyncMock()

        with patch("app.services.agent_service.task_tools.list_tasks",
                   new_callable=AsyncMock,
                   return_value=MOCK_LIST_TASKS_RESULT):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="list_tasks",
                function_args={"completed": False}
            )

            assert result["success"] is True

    @pytest.mark.asyncio
    async def test_execute_get_task(self):
        """Test executing get_task tool."""
        mock_session = AsyncMock()
        mock_result = {
            "success": True,
            "task": MOCK_CREATE_TASK_RESULT["task"]
        }

        with patch("app.services.agent_service.task_tools.get_task",
                   new_callable=AsyncMock,
                   return_value=mock_result):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="get_task",
                function_args={"task_id": str(TEST_TASK_ID)}
            )

            assert result["success"] is True
            assert result["task"]["id"] == str(TEST_TASK_ID)

    @pytest.mark.asyncio
    async def test_execute_complete_task(self):
        """Test executing complete_task tool."""
        mock_session = AsyncMock()

        with patch("app.services.agent_service.task_tools.complete_task",
                   new_callable=AsyncMock,
                   return_value=MOCK_COMPLETE_TASK_RESULT):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="complete_task",
                function_args={"task_id": str(TEST_TASK_ID)}
            )

            assert result["success"] is True
            assert result["task"]["completed"] is True

    @pytest.mark.asyncio
    async def test_execute_delete_task(self):
        """Test executing delete_task tool."""
        mock_session = AsyncMock()

        with patch("app.services.agent_service.task_tools.delete_task",
                   new_callable=AsyncMock,
                   return_value=MOCK_DELETE_TASK_RESULT):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="delete_task",
                function_args={"task_id": str(TEST_TASK_ID)}
            )

            assert result["success"] is True
            assert "deleted successfully" in result["message"]

    @pytest.mark.asyncio
    async def test_execute_unknown_tool(self):
        """Test executing unknown tool returns error."""
        mock_session = AsyncMock()

        service = AgentService()
        result = await service.execute_tool(
            session=mock_session,
            user_id=TEST_USER_ID,
            function_name="unknown_tool",
            function_args={}
        )

        assert result["success"] is False
        assert "Unknown tool function" in result["error"]

    @pytest.mark.asyncio
    async def test_execute_tool_handles_exception(self):
        """Test that tool execution handles exceptions gracefully."""
        mock_session = AsyncMock()

        with patch("app.services.agent_service.task_tools.create_task",
                   new_callable=AsyncMock,
                   side_effect=Exception("Database connection failed")):
            service = AgentService()
            result = await service.execute_tool(
                session=mock_session,
                user_id=TEST_USER_ID,
                function_name="create_task",
                function_args={"title": "test"}
            )

            assert result["success"] is False
            assert "Failed to execute tool" in result["error"]


class TestSingletonInstance:
    """Test singleton agent service instance."""

    def test_singleton_instance_exists(self):
        """Test that singleton instance is created."""
        assert agent_service is not None
        assert isinstance(agent_service, AgentService)

    def test_singleton_has_system_prompt(self):
        """Test that singleton instance has system prompt loaded."""
        assert hasattr(agent_service, "system_prompt")
        assert isinstance(agent_service.system_prompt, str)
        assert len(agent_service.system_prompt) > 0
