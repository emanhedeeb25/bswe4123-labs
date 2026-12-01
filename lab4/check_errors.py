"""Lab 4 - send good and bad requests to both services and show how each one answers.
Usage: python check_errors.py
"""
import httpx

COURSES = "http://localhost:8001"
ENROLL = "http://localhost:8002"

cases = [
    ("create a valid course", "PUT", f"{COURSES}/courses/BSWE4321",
     {"code": "BSWE4321", "title": "Distributed Software Systems", "credits": 2, "capacity": 1}),
    ("lower-case course code", "POST", f"{COURSES}/courses",
     {"code": "bswe4321", "title": "Distributed Software Systems", "credits": 2, "capacity": 40}),
    ("three problems at once", "POST", f"{COURSES}/courses",
     {"code": "BSWE4322", "title": " ", "credits": 9}),
    ("course that does not exist", "GET", f"{COURSES}/courses/BSWE9999", None),
    ("route that does not exist", "GET", f"{COURSES}/lecturers", None),
    ("student id too short", "POST", f"{ENROLL}/enrollments",
     {"student_id": "1234", "course_code": "BSWE4321"}),
    ("valid enrollment", "POST", f"{ENROLL}/enrollments",
     {"student_id": "120201234", "course_code": "BSWE4321"}),
    ("course is now full", "POST", f"{ENROLL}/enrollments",
     {"student_id": "120209999", "course_code": "BSWE4321"}),
]

with httpx.Client(timeout=10.0) as client:
    for title, method, url, body in cases:
        try:
            reply = client.request(method, url, json=body)
        except httpx.ConnectError:
            print(f"\n{title}: cannot connect to {url}. Is the service running?")
            continue
        print(f"\n{title}: {method} {url.split('//')[1]}")
        print(f"  status {reply.status_code} • X-Request-ID {reply.headers.get('X-Request-ID')}")
        print(f"  {reply.text[:300]}")
