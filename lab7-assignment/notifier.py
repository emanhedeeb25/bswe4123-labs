"""Emails the students of a course (a line in outbox.log).   WORKER=A python notifier.py"""
import os
import random
import socket
import sqlite3
import time
from contextlib import closing

from consumer import TemporaryError, run

# in a container every process has PID 1, so the container's host name tells copies apart
WORKER = "notifier-" + (os.getenv("WORKER") or socket.gethostname())
DELAY = float(os.getenv("NOTIFY_DELAY", "0.5"))
FAIL_RATE = float(os.getenv("NOTIFY_FAIL_RATE", "0"))
OUTBOX = "outbox.log"
DB = "notifier.db"      

STUDENTS = {
    "BSWE2210": ["120200001", "120200002"],
    "BSWE3311": ["120200003", "120200004"],
    "BSWE3420": ["120200005", "120200006"],
    "BSWE4123": ["120200007", "120200008"],
    "BSWE4321": ["120200009", "120200010"],
}


def open_db():
    db = sqlite3.connect(DB, timeout=30, isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS handled (message_id TEXT PRIMARY KEY)")
    return db


def send_emails(event, say) -> bool:
    mid = event["message_id"]
    time.sleep(DELAY)                   
    if random.random() < FAIL_RATE:
        raise TemporaryError("mail server not answering")
    with closing(open_db()) as db:
        db.execute("BEGIN IMMEDIATE")   
        try:
            if db.execute("SELECT 1 FROM handled WHERE message_id = ?", (mid,)).fetchone():
                db.execute("ROLLBACK")
                return False
           
            sent = ""
            if os.path.exists(OUTBOX):
                with open(OUTBOX, encoding="utf-8") as f:
                    sent = f.read()
            with open(OUTBOX, "a", encoding="utf-8") as f:
                for student in STUDENTS.get(event["course_code"], []):
                    if f"{mid} to {student}:" not in sent:
                        f.write(f"{WORKER} {mid} to {student}: {event['course_code']} exam "
                                f"{event['day']} {event['start_hour']}:00 room {event['room_id']}\n")
                f.flush()
                os.fsync(f.fileno())
            db.execute("INSERT INTO handled VALUES (?)", (mid,))
            db.execute("COMMIT")
            return True
        except BaseException:
            db.execute("ROLLBACK")
            raise


if __name__ == "__main__":
    run("exam.notifications", WORKER, send_emails)
