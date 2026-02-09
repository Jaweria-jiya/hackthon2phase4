"""add_tool_calls_to_messages

Revision ID: 0b0b42787989
Revises: 75fe1d6563e5
Create Date: 2026-02-07 21:34:55.064090

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '0b0b42787989'
down_revision: Union[str, None] = '75fe1d6563e5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add tool_calls JSON column to messages table.
    Used to store pending confirmations and tool call metadata.
    """
    op.add_column(
        'messages',
        sa.Column('tool_calls', postgresql.JSON(astext_type=sa.Text()), nullable=True)
    )


def downgrade() -> None:
    """
    Remove tool_calls column from messages table.
    """
    op.drop_column('messages', 'tool_calls')
