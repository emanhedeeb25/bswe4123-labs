"""Lab Assignment 4 - send many exam requests to the Exam Scheduler Service.

Every exam gets its own day, so a free room always exists when the services work.
That way the only reason for a failure is the failure rate of the Room Booking Service.

Usage:
    python send_exams.py                  # 50 exams, ids EX1000 to EX1049
    python send_exams.py 60 2000          # 60 exams, ids EX2000 to EX2059
"""
import datetime as dt
import random
import sys
import time

import httpx

SCHEDULER = "http://127.0.0.1:8001"

count = int(sys.argv[1]) if len(sys.argv) > 1 else 50
first = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
first_day = dt.date.today() + dt.timedelta(days=1)

statuses = {}
with httpx.Client(timeout=60.0) as client:
    for i in range(count):
        exam = {
            "id": f"EX{first + i:04d}",
            "course_code": "BSWE4123",
            "day": (first_day + dt.timedelta(days=i)).isoformat(),
            "start_hour": 9,
            "end_hour": 11,
            "number_of_students": random.randint(10, 90),
        }
        start = time.perf_counter()
        reply = client.post(f"{SCHEDULER}/exams", json=exam)
        seconds = time.perf_counter() - start
        statuses[reply.status_code] = statuses.get(reply.status_code, 0) + 1
        print(f"{exam['id']}: {reply.status_code} in {seconds:.2f} s "
              f"(request id {reply.headers.get('X-Request-ID')})")

print("\nstatus codes:", dict(sorted(statuses.items())))
