🛠️ Skill 3: Recurring Task Worker
File: skills/phase5_recurring_worker.skill
Maqsad: Wo background service jo puri task hone par nayi task banaye.

Skill: Create Recurring Task Worker Service

Role: Microservice Developer

Context:We need a background service that listens to task-events to handle recurring logic.

Instructions:

Create a new Python file backend/recurring_worker.py.
Write a subscription handler for Dapr input binding or subscription on topic task-events.
Logic:
Parse incoming event.
Check if event_type is "task_completed" and if recurring_rule exists.
Calculate the next due_date based on the rule (add 1 day for daily, 7 days for weekly).
Make an internal HTTP call to the Backend API (POST /api/{user_id}/tasks) to create the new task.
Set the new task's due_date to the calculated date.
Ensure this worker runs indefinitely.
Output:Complete Python code for the recurring worker.