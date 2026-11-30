"""Lab 3 - Enrollment Service: a second service that calls the Courses Service over HTTP."""
import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from concurrent.futures import ThreadPoolExecutor

COURSES_URL = os.getenv("COURSES_URL", "http://localhost:8001")
TIMEOUT = float(os.getenv("COURSES_TIMEOUT", "2.0"))
app = FastAPI(title="Enrollment Service")
courses_api = httpx.Client(base_url=COURSES_URL, timeout=TIMEOUT)
class EnrollmentRequest(BaseModel):
  student_id: str = Field(min_length=5, examples=["120201234"])
  course_code: str = Field(examples=["BSWE4321"])

enrollments: dict[str, set[str]] = {}
def fetch_course(code: str) -> dict:
    """Ask the Courses Service for one course, and turn its failures into clear errors."""
    try:
      reply = courses_api.get(f"/courses/{code}")
    except httpx.TimeoutException:
      raise HTTPException(504, "The Courses Service did not answer in time")
    except httpx.ConnectError:
      raise HTTPException(503, "The Courses Service is unavailable")
    if reply.status_code == 404:
      raise HTTPException(404, f"Course {code} not found")
    reply.raise_for_status()
    return reply.json()
@app.get("/config")
def config():
    return {"courses_url": COURSES_URL, "timeout_seconds": TIMEOUT}
@app.post("/enrollments", status_code=201)
def enroll(request: EnrollmentRequest):
    course = fetch_course(request.course_code)            
# a call to another service
    taken = sum(request.course_code in codes for codes in enrollments.values())
    if taken >= course["capacity"]:
      raise HTTPException(409, "The course is full")
    codes = enrollments.setdefault(request.student_id, set())
    if request.course_code in codes:
      raise HTTPException(409, "The student is already enrolled")
    codes.add(request.course_code)
    return {"student_id": request.student_id, "course": course}
@app.get("/students/{student_id}/schedule")
def schedule(student_id: str):
    codes = sorted(enrollments.get(student_id, set()))

    def safe_fetch(code):
        try:
            return fetch_course(code)
        except HTTPException as e:
            if e.status_code in (503, 504):
                return {"code": code, "available": False}
            raise

    with ThreadPoolExecutor(max_workers=10) as pool:
        courses = list(pool.map(safe_fetch, codes))
    partial = any(c.get("available") is False for c in courses)
    return {"student_id": student_id, "courses": courses, "partial": partial}



