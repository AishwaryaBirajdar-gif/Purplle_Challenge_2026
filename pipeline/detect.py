import cv2
import json
import numpy as np
import uuid
import os
import requests
from datetime import datetime, timezone
from ultralytics import YOLO

# --- Environment Detection ---
if os.environ.get("DOCKER_ENV") == "true":
    API_URL = "http://api:8000/events/ingest"
else:
    API_URL = "http://127.0.0.1:8000/events/ingest"

# Setup
os.makedirs("data/events", exist_ok=True)
with open('pipeline/store_layout.json', 'r') as f:
    layout_data = json.load(f)

visitor_data = {} 
total_entries = 0 # Global counter

def update_terminal_dashboard(visitor_count):
    print("\033[H\033[J", end="") # Clears screen
    print("============================================")
    print("   STORE INTELLIGENCE - LIVE OPERATIONS     ")
    print("============================================")
    print(f" [STATUS]   : MONITORING LIVE FEEDS")
    print(f" [LOCATION] : {layout_data.get('store_id', 'STORE_BLR_002')}")
    print("--------------------------------------------")
    print(f" [ACTIVE]   : {visitor_count} Visitors in frame")
    print(f" [TOTAL]    : {total_entries} Entries recorded")
    print("--------------------------------------------")
    print(f" [SYSTEM]   : {datetime.now().strftime('%H:%M:%S')} | API: CONNECTED")
    print("============================================")
    print(" Press 'q' to stop surveillance.")
    
def send_to_api(event):
    try:
        requests.post(API_URL, json=[event])
    except:
        pass

def create_event(event_type, visitor_id, zone_id, is_staff=False, dwell_ms=0):
    return {
        "event_id": str(uuid.uuid4()),
        "store_id": layout_data.get("store_id", "STORE_BLR_002"),
        "camera_id": "CAM_05", 
        "visitor_id": visitor_id,
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "zone_id": zone_id,
        "dwell_ms": dwell_ms,
        "is_staff": is_staff,
        "confidence": 0.95,
        "metadata": {"session_seq": 1}
    }

def is_point_in_zone(point, zone_name):
    polygon = np.array(layout_data['zones'].get(zone_name, []), np.int32)
    return cv2.pointPolygonTest(polygon, (int(point[0]), int(point[1])), False) >= 0

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture("data/videos/CAM 5.mp4")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break

    # verbose=False cleans up your terminal
    results = model.track(frame, persist=True, classes=[0], verbose=False)
    
    current_ids = []
    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        track_ids = results[0].boxes.id.cpu().numpy().astype(int)

        for box, track_id in zip(boxes, track_ids):
            current_ids.append(track_id)
            center = (int((box[0] + box[2]) / 2), int((box[1] + box[3]) / 2))
            
            # Logic: ENTRY / ZONE_ENTER
            if track_id not in visitor_data:
                total_entries += 1
                visitor_data[track_id] = {"zone": None}
                send_to_api(create_event("ENTRY", f"VIS_{track_id}", None))
            
            # Zone Tracking
            for zone_name in layout_data['zones'].keys():
                if is_point_in_zone(center, zone_name):
                    if visitor_data[track_id]["zone"] != zone_name:
                        visitor_data[track_id]["zone"] = zone_name
                        send_to_api(create_event("ZONE_ENTER", f"VIS_{track_id}", zone_name))
                    break

            cv2.circle(frame, center, 5, (0, 255, 0), -1)
            cv2.putText(frame, f"ID:{track_id}", (center[0], center[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    # Clean Exit Logic
    for tid in list(visitor_data.keys()):
        if tid not in track_ids:
            send_to_api(create_event("EXIT", f"VIS_{tid}", None))
            del visitor_data[tid]

    update_terminal_dashboard(len(visitor_data))
    cv2.imshow("Store Intelligence - Live", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()