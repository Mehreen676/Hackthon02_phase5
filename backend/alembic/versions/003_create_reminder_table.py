"""Create reminder table for task reminders and notifications.

Revision ID: 003_create_reminder_table
Revises: 002_add_recurring_task_schedule
Create Date: 2026-02-04 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_create_reminder_table'
down_revision = '002_add_recurring_task_schedule'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create reminder table to track task reminders."""
    op.create_table(
        'reminder',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('task_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('reminder_time', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('lead_time_hours', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, server_default='pending'),
        sa.Column('delivered_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )

    # Create indexes for common queries
    op.create_index('idx_reminder_task_id', 'reminder', ['task_id'])
    op.create_index('idx_reminder_user_id', 'reminder', ['user_id'])
    op.create_index('idx_reminder_time', 'reminder', ['reminder_time'])
    op.create_index('idx_reminder_status', 'reminder', ['status'])


def downgrade() -> None:
    """Remove reminder table."""
    op.drop_index('idx_reminder_status', table_name='reminder')
    op.drop_index('idx_reminder_time', table_name='reminder')
    op.drop_index('idx_reminder_user_id', table_name='reminder')
    op.drop_index('idx_reminder_task_id', table_name='reminder')
    op.drop_table('reminder')
