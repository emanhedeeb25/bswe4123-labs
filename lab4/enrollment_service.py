"""Lab 3 - Enrollment Service: a second service that calls the Courses Service over HTTP.
Lab 4 - stricter validation, one error format, JSON logs, and the request id passed on to the Courses Service."""
import os
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from observability import request_id, setup

COURSES_URL = os.getenv("COURSES_URL", "http://localhost:8001")
TIMEOUT = float(os.getenv("COURSES_TIMEOUT", "2.0"))

app = FastAPI(title="Enrollment Service")
log = setup(app, "enrollment")
courses_api = httpx.Client(base_url=COURSES_URL, timeout=TIMEOUT)


class EnrollmentRequest(BaseModel):
    student_id: str = Field(pattern=r"^\d{9}$", examples=["120201234"])
    course_code: str = Field(pattern=r"^[A-Z]{4}\d{4}$", examples=["BSWE4321"])


enrollments: dict[str, set[str]] = {}


def fetch_course(code: str) -> dict:
    """Ask the Courses Service for one course, and turn its failures into clear errors."""
    start = time.perf_counter()
    try:
        reply = courses_api.get(f"/courses/{code}", headers={"X-Request-ID": request_id()})
    except httpx.TimeoutException:
        log.warning("courses service timed out", extra={"fields": {"code": code, "timeout_s": TIMEOUT}})
        raise HTTPException(504, "The Courses Service did not answer in time")
    except httpx.ConnectError:
        log.error("courses service unreachable", extra={"fields": {"code": code, "url": COURSES_URL}})
        raise HTTPException(503, "The Courses Service is unavailable")
    log.info("called courses service", extra={"fields": {
        "code": code, "status": reply.status_code,
        "duration_ms": round((time.perf_counter() - start) * 1000, 1)}})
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
    taken = sum(request.course_code in codes for codes in enrollments.values())
    if taken >= course["capacity"]:
        log.info("course full", extra={"fields": {"code": request.course_code, "capacity": course["capacity"]}})
        raise HTTPException(409, "The course is full")
    codes = enrollments.setdefault(request.student_id, set())
    if request.course_code in codes:
        raise HTTPException(409, "The student is already enrolled")
    codes.add(request.course_code)
    log.info("student enrolled", extra={"fields": {"student_id": request.student_id, "code": request.course_code}})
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

