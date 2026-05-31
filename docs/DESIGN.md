# System Architecture: Store Intelligence Pipeline

## Overview
The system follows a decoupled, producer-consumer pipeline. `detect.py` performs computer vision at the edge, outputting structured events. `main.py` (FastAPI) acts as the intelligence layer, ingesting events and computing real-time business KPIs (conversion rates, funnel drop-off, and dwell times).

## AI-Assisted Decisions
1. **Zone Detection:** The AI suggested using pre-trained segmentation models for zone classification. I overrode this and used geometric polygon math (`cv2.pointPolygonTest`) instead. This ensures deterministic, high-speed performance, which is vital for real-time processing in retail environments.
2. **Staff Filtering:** I implemented a rule-based exclusion, which I verified against the provided clips. I specifically overrode an AI suggestion to use a VLM (Vision Language Model) for staff identification, as the latency would have been too high for a real-time production pipeline.