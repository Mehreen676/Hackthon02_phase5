"""Add Phase V fields to Task table.

Revision ID: 001_add_phase_v_fields
Revises:
Create Date: 2026-02-03 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_add_phase_v_fields'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add Phase V fields to Task table."""
    # Create user table first
    op.create_table(
        'user',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('timezone_preference', sa.String(), nullable=False, server_default='UTC'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )

    # Create task table with Phase V fields
    op.create_table(
        'task',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('due_date', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('priority', sa.String(10), nullable=False, server_default='Medium'),
        sa.Column('tags', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='[]'),
        sa.Column('recurring_rule', sa.String(255), nullable=True),
        sa.Column('reminder_settings', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('completed_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint("status IN ('pending', 'completed')"),
        sa.CheckConstraint("priority IN ('High', 'Medium', 'Low')")
    )

    # Create indexes for common queries
    op.create_index('idx_task_user_id', 'task', ['user_id'])
    op.create_index('idx_task_status', 'task', ['status'])
    op.create_index('idx_task_due_date', 'task', ['due_date'])
    op.create_index('idx_task_priority', 'task', ['priority'])
    op.create_index('idx_task_tags', 'task', ['tags'], postgresql_using='gin')
    op.create_index('idx_task_created_at', 'task', ['created_at'], postgresql_using='desc')


def downgrade() -> None:
    """Remove Phase V tables."""
    op.drop_index('idx_task_created_at', table_name='task')
    op.drop_index('idx_task_tags', table_name='task')
    op.drop_index('idx_task_priority', table_name='task')
    op.drop_index('idx_task_due_date', table_name='task')
    op.drop_index('idx_task_status', table_name='task')
    op.drop_index('idx_task_user_id', table_name='task')
    op.drop_table('task')
    op.drop_table('user')
