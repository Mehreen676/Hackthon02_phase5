🛠️ Skill 2: Dapr Pub/Sub Integration
File: skills/phase5_dapr_pubsub.skill
Maqsad: App ko Kafka se judne ke liye Dapr use karna.

Skill: Integrate Dapr Pub/Sub for Kafka

Role: Cloud Native Backend Developer

Context:We need to decouple our app from Kafka using Dapr. Do not use kafka-python directly.

Instructions:

Identify the backend API endpoints where tasks are Created, Updated, or Completed.
In these endpoints, after saving to the database, publish an event to Dapr.
Use HTTP POST to http://localhost:3500/v1.0/publish/kafka-pubsub/task-events.
Construct the JSON body:{ "event_type": "task_created" (or updated/completed), "task_id": <task.id>, "user_id": "", "data": { }, "timestamp": ""}
Add error handling for the Dapr call (log if Dapr is unavailable).
Output:Modified API endpoint code including the Dapr publishing logic.