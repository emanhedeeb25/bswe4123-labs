"""Lab 4 - send many requests through the Enrollment Service, to fill the logs with data.
Usage: python load_test.py
"""
import random

import httpx

COURSES = "http://localhost:8001"
ENROLL = "http://localhost:8002"
codes = ["BSWE4321", "BSWE4123", "BSWE3311", "BSWE3420", "BSWE2210"]

with httpx.Client(timeout=30.0) as client:
    for code in codes:
        client.put(f"{COURSES}/courses/{code}",
                   json={"code": code, "title": f"Course {code}", "credits": 3, "capacity": 25})
    statuses = {}
    for i in range(100):
        student = f"1202{random.randint(0, 99999):05d}"
        code = random.choice(codes + ["BSWE9999"])  # some requests ask for a missing course
        reply = client.post(f"{ENROLL}/enrollments", json={"student_id": student, "course_code": code})
        statuses[reply.status_code] = statuses.get(reply.status_code, 0) + 1
    print("status codes:", dict(sorted(statuses.items())))
