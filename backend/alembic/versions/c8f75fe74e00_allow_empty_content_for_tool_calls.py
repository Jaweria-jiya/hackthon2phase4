"""allow_empty_content_for_tool_calls

Revision ID: c8f75fe74e00
Revises: 0b0b42787989
Create Date: 2026-02-07 21:47:42.991343

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c8f75fe74e00'
down_revision: Union[str, None] = '0b0b42787989'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Modify content length constraint to allow empty content when finish_reason = 'tool_calls'.

    OpenAI returns empty content when the response includes tool_calls.
    This is a valid response pattern that should be allowed in the database.
    """
    # Drop the old constraint
    op.execute("ALTER TABLE messages DROP CONSTRAINT IF EXISTS check_content_length")

    # Add new constraint that allows empty content only when finish_reason = 'tool_calls'
    op.execute("""
        ALTER TABLE messages ADD CONSTRAINT check_content_length
        CHECK (
            (finish_reason = 'tool_calls' AND LENGTH(content) >= 0 AND LENGTH(content) <= 10000)
            OR
            (finish_reason != 'tool_calls' AND LENGTH(content) > 0 AND LENGTH(content) <= 10000)
            OR
            (finish_reason IS NULL AND LENGTH(content) > 0 AND LENGTH(content) <= 10000)
        )
    """)


def downgrade() -> None:
    """
    Revert to original constraint that requires non-empty content.
    """
    # Drop the modified constraint
    op.execute("ALTER TABLE messages DROP CONSTRAINT IF EXISTS check_content_length")

    # Restore original constraint
    op.execute("""
        ALTER TABLE messages ADD CONSTRAINT check_content_length
        CHECK (LENGTH(content) > 0 AND LENGTH(content) <= 10000)
    """)
