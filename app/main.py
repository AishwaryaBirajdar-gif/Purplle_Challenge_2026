from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import json
import os
import pandas as pd
from datetime import datetime, timezone

app = FastAPI()

# --- Models ---
class Event(BaseModel):
    event_id: str
    store_id: str
    camera_id: str
    visitor_id: str
    event_type: str
    timestamp: str
    zone_id: Optional[str] = None
    dwell_ms: int
    is_staff: bool
    confidence: float
    metadata: dict

# Define file paths
EVENTS_FILE = os.path.join(os.getcwd(), "data", "events", "events.jsonl")
POS_FILE = "data/pos/Brigade_Bangalore_10_April_26.csv"

# --- Middleware for Logging ---
@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    print(f"Path: {request.url.path} | Status: {response.status_code}")
    return response

# --- Endpoints ---
@app.get("/")
def read_root():
    return {"message": "Store Intelligence API is running."}

@app.get("/dashboard")
async def get_dashboard():
    """Serves the web-based metrics dashboard."""
    return FileResponse("app/index.html")

@app.post("/events/ingest")
async def ingest_events(events: List[Event]):
    os.makedirs(os.path.dirname(EVENTS_FILE), exist_ok=True)
    with open(EVENTS_FILE, "a") as f:
        for event in events:
            # Pydantic's .json() is deprecated in newer versions, 
            # using .model_dump_json() if available or sticking to standard
            f.write(json.dumps(event.dict()) + "\n")
    return {"status": "success", "count": len(events)}

@app.get("/health")
def health():
    if os.path.exists(EVENTS_FILE):
        mtime = os.path.getmtime(EVENTS_FILE)
        last_event = datetime.fromtimestamp(mtime, tz=timezone.utc)
        is_stale = (datetime.now(timezone.utc) - last_event).total_seconds() > 600
        return {"status": "STALE_FEED" if is_stale else "ok", "last_event": last_event.isoformat()}
    return {"status": "no_data"}

@app.get("/stores/{store_id}/metrics")
def get_metrics(store_id: str):
    unique_visitors = set()
    if os.path.exists(EVENTS_FILE):
        with open(EVENTS_FILE, "r") as f:
            for line in f:
                event = json.loads(line)
                if event['store_id'] == store_id and not event['is_staff']:
                    unique_visitors.add(event['visitor_id'])
    
    return {
        "store_id": store_id,
        "unique_visitors": len(unique_visitors),
        "total_transactions": 0, 
        "conversion_rate_percent": 0.0
    }