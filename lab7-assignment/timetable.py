"""Keeps the exams of each day in timetable.json. Run ONE copy."""
import json
import os

from consumer import run

FILE = "timetable.json"


def add_exam(event, say) -> bool:
    data = {"handled": [], "days": {}}
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            data = json.load(f)
    if event["message_id"] in data["handled"]:
        return False
    exams = data["days"].setdefault(event["day"], [])
    if all(e["exam_id"] != event["exam_id"] for e in exams):
        exams.append({k: event[k] for k in
                      ("exam_id", "course_code", "start_hour", "end_hour", "room_id")})
    data["handled"].append(event["message_id"])
    
    with open(FILE + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(FILE + ".tmp", FILE)
    return True


if __name__ == "__main__":
    run("exam.timetable", "timetable", add_exam)

