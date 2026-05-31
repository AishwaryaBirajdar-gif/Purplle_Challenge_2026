Store Intelligence Pipeline
Install requirements: pip install -r requirements.txt

Run detection: python pipeline/detect.py (Outputs to data/events/events.jsonl)

Start API: docker-compose up

Access metrics at: http://localhost:8000/stores/STORE_BLR_002/metrics

Part E: Live Dashboard
I implemented a real-time terminal-based dashboard that renders current session counts and zone activity directly in the terminal interface. This provides immediate operational awareness without the overhead of a heavy browser-based UI.