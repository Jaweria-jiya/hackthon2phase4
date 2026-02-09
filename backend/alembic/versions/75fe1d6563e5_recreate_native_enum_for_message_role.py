"""recreate_native_enum_for_message_role

Revision ID: 75fe1d6563e5
Revises: fdaba144aebb
Create Date: 2026-02-07 21:01:29.977824

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '75fe1d6563e5'
down_revision: Union[str, None] = 'fdaba144aebb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Recreate native PostgreSQL ENUM type for message roles.
    This fixes the 'operator does not exist: character varying = messagerole' error.
    """
    # Step 1: Create the ENUM type (idempotent - won't fail if exists)
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE messagerole AS ENUM ('system', 'user', 'assistant', 'tool');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)

    # Step 2: Convert column from VARCHAR to native ENUM
    op.execute("""
        ALTER TABLE messages
        ALTER COLUMN role TYPE messagerole
        USING role::messagerole
    """)


def downgrade() -> None:
    """
    Revert to VARCHAR with CHECK constraint.
    """
    # Convert back to VARCHAR
    op.execute("""
        ALTER TABLE messages
        ALTER COLUMN role TYPE VARCHAR(20)
        USING role::text
    """)

    # Drop enum type
    op.execute("DROP TYPE IF EXISTS messagerole CASCADE")
