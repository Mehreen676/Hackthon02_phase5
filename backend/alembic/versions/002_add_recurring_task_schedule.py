"""Add RecurringTaskSchedule table for tracking recurring task instances.

Revision ID: 002_add_recurring_task_schedule
Revises: 001_add_phase_v_fields
Create Date: 2026-02-03 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002_add_recurring_task_schedule'
down_revision = '001_add_phase_v_fields'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create RecurringTaskSchedule table to track recurring task instances."""
    op.create_table(
        'recurring_task_schedule',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('task_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('recurring_rule', sa.String(255), nullable=False),
        sa.Column('next_occurrence', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('last_created_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )

    # Create indexes for common queries
    op.create_index('idx_recurring_task_id', 'recurring_task_schedule', ['task_id'])
    op.create_index('idx_recurring_user_id', 'recurring_task_schedule', ['user_id'])
    op.create_index('idx_recurring_next_occurrence', 'recurring_task_schedule', ['next_occurrence'])
    op.create_index('idx_recurring_created_at', 'recurring_task_schedule', ['created_at'], postgresql_using='desc')


def downgrade() -> None:
    """Remove RecurringTaskSchedule table."""
    op.drop_index('idx_recurring_created_at', table_name='recurring_task_schedule')
    op.drop_index('idx_recurring_next_occurrence', table_name='recurring_task_schedule')
    op.drop_index('idx_recurring_user_id', table_name='recurring_task_schedule')
    op.drop_index('idx_recurring_task_id', table_name='recurring_task_schedule')
    op.drop_table('recurring_task_schedule')
