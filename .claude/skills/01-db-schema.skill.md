🛠️ Skill 1: Database Schema Evolution
File: skills/phase5_db_update.skill
Maqsad: Database ko advanced fields ke liye update karna.

Skill: Update Phase 5 Database Schema

Role: Database Architect

Context:We are transitioning to Phase 5 which requires advanced task features.

Instructions:

Locate the existing Task model in the backend (backend/models.py).
Add the following new fields with proper SQLModel types:
due_date: Optional[datetime]
priority: Optional[str] (Constraint: must be 'low', 'medium', or 'high')
tags: Optional[str] (JSON array storage)
recurring_rule: Optional[str] (Constraint: 'daily', 'weekly', 'monthly')
Ensure the table creation logic handles these new columns.
If using Alembic, generate a migration. If using simple create_engine, ensure create_tables is called to reflect changes.
Output:Updated Python code for the model class.