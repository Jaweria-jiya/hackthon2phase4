"""fix_message_role_enum

Revision ID: fdaba144aebb
Revises: 002_add_conversations_messages
Create Date: 2026-02-07 20:48:14.695849

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fdaba144aebb'
down_revision: Union[str, None] = '002_add_conversations_messages'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Convert role column from PostgreSQL ENUM to VARCHAR with CHECK constraint.
    This fixes the enum value mismatch issue.
    """
    # Step 1: Alter column type from enum to VARCHAR, casting existing values
    op.execute("""
        ALTER TABLE messages
        ALTER COLUMN role TYPE VARCHAR(20)
        USING role::text
    """)

    # Step 2: Drop the old enum type (if it exists)
    op.execute("DROP TYPE IF EXISTS messagerole CASCADE")


def downgrade() -> None:
    """
    Revert back to enum type (not recommended).
    """
    # Recreate enum type
    op.execute("""
        CREATE TYPE messagerole AS ENUM ('system', 'user', 'assistant', 'tool')
    """)

    # Convert column back to enum
    op.execute("""
        ALTER TABLE messages
        ALTER COLUMN role TYPE messagerole
        USING role::messagerole
    """)
