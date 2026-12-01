"""Lab 4 - send one enrollment with a request id that you choose, so you can find it in the logs.
Usage: python trace_one.py lab4-eman-1
"""
import sys

import httpx

rid = sys.argv[1] if len(sys.argv) > 1 else "lab4-test-1"
reply = httpx.post("http://localhost:8002/enrollments", headers={"X-Request-ID": rid},
                   json={"student_id": "120201111", "course_code": "BSWE4321"},
                   timeout=10.0)
print(f"status {reply.status_code} • X-Request-ID {reply.headers.get('X-Request-ID')}")
print(reply.text)
