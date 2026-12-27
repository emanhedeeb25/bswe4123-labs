"""The numbers for step 4.   python report.py"""
import json
from collections import Counter

from messaging import QUEUES, connect, declare


def read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.startswith("{")]


booked = {e["exam_id"] for e in read("scheduler.log") if e["message"] == "exam booked"}
with open("outbox.log", encoding="utf-8") as f:
    mails = [line.split() for line in f]
print("exams booked:", len(booked))
print("emails per worker:", dict(sorted(Counter(m[0] for m in mails).items())))
print("emails total:", len(mails), " duplicates:", len(mails) - len({(m[1], m[3]) for m in mails}))
for name in ("notifier-A", "notifier-B", "timetable"):
    count = Counter(e["message"] for e in read(f"{name}.log"))
    print(f"{name}: handled={count['handled']} retries={count['failed, will retry']} "
          f"dead={count['gave up, to dead-letter queue']} redelivered={count['redelivered']}")
with connect() as conn:
    ch = conn.channel()
    for queue, binding in QUEUES.items():
        declare(ch, queue, binding)
    for q in ("exam.notifications", "exam.timetable"):
        print(f"{q}.dead:", ch.queue_declare(f"{q}.dead", passive=True).method.message_count)
with open("timetable.json", encoding="utf-8") as f:
    rows = Counter(e["exam_id"] for day in json.load(f)["days"].values() for e in day)
print("timetable rows:", sum(rows.values()))
print("every booked exam exactly once:", set(rows) == booked and all(n == 1 for n in rows.values()))
