# Engineering Choices

## 1. Detection Model
* **Options Considered:** YOLOv8n, YOLOv9, and custom Faster-RCNN.
* **AI Suggestion:** Recommended YOLOv9 for higher accuracy.
* **Final Choice:** I chose YOLOv8n.
* **Reasoning:** YOLOv8n provides the best trade-off between inference speed (crucial for real-time video) and detection accuracy on 1080p footage. It allows the system to maintain a high frame rate while keeping the system lightweight for the containerized deployment.

## 2. Event Schema Design
* **Options Considered:** SQL Database, Parquet, and JSONL.
* **AI Suggestion:** Suggested a SQL database for easier relational querying.
* **Final Choice:** I chose JSONL.
* **Reasoning:** JSONL is append-only and requires zero infrastructure setup. This ensures data integrity and portability, allowing the judges to run the entire system via `docker-compose` without needing to configure external database services.

## 3. API Architecture Choice
* **Options Considered:** Flask and FastAPI.
* **AI Suggestion:** Suggested Flask for its simplicity.
* **Final Choice:** I chose FastAPI.
* **Reasoning:** FastAPI’s native `async` support and automatic Pydantic validation ensure data integrity for the conversion rate metrics. It is more robust for production-grade ingestion and provides built-in documentation, which is superior for maintainable software.