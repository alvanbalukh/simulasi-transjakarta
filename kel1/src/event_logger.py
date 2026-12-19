
import json
import os
from datetime import datetime


class EventLogger:

    def __init__(self):
        self.events = []

    def log(self, event_type, message, bus_id=None):
        event = {
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            ),
            "event_type": event_type,
            "bus_id": bus_id,
            "message": message
        }

        self.events.append(event)

    def display_events(self):
        print("\n========== EVENT LOG ==========")

        if not self.events:
            print("Belum ada aktivitas.")
            return

        for event in self.events:
            print(
                f"[{event['timestamp']}] "
                f"{event['event_type']} | "
                f"{event['message']}"
            )

    def export_json(self, file_path="output/event_log.json"):
        os.makedirs(
            os.path.dirname(file_path) or ".",
            exist_ok=True
        )

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(
                self.events,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(f"Event log berhasil disimpan: {file_path}")
