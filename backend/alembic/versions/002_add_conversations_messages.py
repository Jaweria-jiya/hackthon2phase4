"""add conversations and messages tables

Revision ID: 002_add_conversations_messages
Revises: 16b04d3c6d04
Create Date: 2026-02-06

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002_add_conversations_messages'
down_revision = '16b04d3c6d04'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(500), nullable=True),
        sa.Column('model', sa.String(100), nullable=False, server_default='gpt-4'),
        sa.Column('system_prompt', sa.Text(), nullable=True),
        sa.Column('total_tokens', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.CheckConstraint('total_tokens >= 0', name='check_total_tokens_positive'),
        sa.CheckConstraint('LENGTH(title) <= 500', name='check_title_length')
    )

    # Create indexes for conversations
    op.create_index('idx_conversations_user_created', 'conversations', ['user_id', sa.text('created_at DESC')])
    op.create_index('idx_conversations_user_updated', 'conversations', ['user_id', sa.text('updated_at DESC')])

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('sequence', sa.Integer(), nullable=False),
        sa.Column('token_count', sa.Integer(), nullable=True),
        sa.Column('model', sa.String(100), nullable=True),
        sa.Column('finish_reason', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.CheckConstraint("role IN ('system', 'user', 'assistant', 'tool')", name='check_role_valid'),
        sa.CheckConstraint('LENGTH(content) > 0 AND LENGTH(content) <= 10000', name='check_content_length'),
        sa.CheckConstraint('sequence > 0', name='check_sequence_positive'),
        sa.UniqueConstraint('conversation_id', 'sequence', name='uq_conversation_sequence')
    )

    # Create indexes for messages
    op.create_index('idx_messages_conversation_sequence', 'messages', ['conversation_id', 'sequence'])


def downgrade() -> None:
    # Drop messages table (cascade will handle foreign keys)
    op.drop_index('idx_messages_conversation_sequence', table_name='messages')
    op.drop_table('messages')

    # Drop conversations table
    op.drop_index('idx_conversations_user_updated', table_name='conversations')
    op.drop_index('idx_conversations_user_created', table_name='conversations')
    op.drop_table('conversations')
