"""Lab 3 - Enrollment Service: a second service that calls the Courses Service over HTTP.
Lab 4 - validation, one error format, JSON logs, request ids, and 502 for upstream failures.
Lab 5 - Idempotency-Key on POST /enrollments, and a switch that "loses" the first reply."""
import asyncio
import hashlib
import os
import time

import httpx
from fastapi import FastAPI, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field

from messaging import publish
from observability import request_id, setup

COURSES_URL = os.getenv("COURSES_URL", "http://localhost:8001")
TIMEOUT = float(os.getenv("COURSES_TIMEOUT", "2.0"))
LOSE_FIRST_REPLY = os.getenv("LOSE_FIRST_REPLY") == "1"   # Lab 5: simulate a lost reply

app = FastAPI(title="Enrollment Service")
seen_request_ids: set[str] = set()


@app.middleware("http")
async def lose_first_reply(request: Request, call_next):
    """Do the work, then hold the reply of the FIRST attempt of each request for 3 s,
    so the client times out although the enrollment was saved: a lost reply."""
    response = await call_next(request)
    rid = request.headers.get("X-Request-ID")
    if LOSE_FIRST_REPLY and request.method == "POST" and rid and rid not in seen_request_ids:
        seen_request_ids.add(rid)
        await asyncio.sleep(3)
    return response


log = setup(app, "enrollment")
courses_api = httpx.Client(base_url=COURSES_URL, timeout=TIMEOUT)


class EnrollmentRequest(BaseModel):
    student_id: str = Field(pattern=r"^\d{9}$", examples=["120201234"])
    course_code: str = Field(pattern=r"^[A-Z]{4}\d{4}$", examples=["BSWE4321"])


enrollments: dict[str, set[str]] = {}       # student_id -> course codes
saved_replies: dict[str, dict] = {}         # Idempotency-Key -> what we answered the first time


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
    if reply.status_code >= 500:
        log.error("courses service failed", extra={"fields": {"code": code, "status": reply.status_code}})
        raise HTTPException(502, "The Courses Service failed to answer correctly")
    return reply.json()


@app.get("/config")
def config():
    return {"courses_url": COURSES_URL, "timeout_seconds": TIMEOUT, "lose_first_reply": LOSE_FIRST_REPLY}


@app.post("/enrollments", status_code=201)
def enroll(request: EnrollmentRequest, response: Response,
           idempotency_key: str | None = Header(default=None, min_length=8, max_length=64)):
    # The same key must always come with the same request body.
    fingerprint = hashlib.sha256(request.model_dump_json().encode()).hexdigest()
    if idempotency_key and idempotency_key in saved_replies:
        saved = saved_replies[idempotency_key]
        if saved["fingerprint"] != fingerprint:
            raise HTTPException(422, "This Idempotency-Key was already used for a different request")
        log.info("idempotent replay", extra={"fields": {"key": idempotency_key}})
        response.headers["Idempotent-Replayed"] = "true"
        return saved["body"]                      # the same answer as the first time; no new work

    course = fetch_course(request.course_code)
    taken = sum(request.course_code in codes for codes in enrollments.values())
    if taken >= course["capacity"]:
        raise HTTPException(409, "The course is full")
    codes = enrollments.setdefault(request.student_id, set())
    if request.course_code in codes:
        raise HTTPException(409, "The student is already enrolled")
    codes.add(request.course_code)
    body = {"student_id": request.student_id, "course": course}
    if idempotency_key:                           # only successful results are saved
        saved_replies[idempotency_key] = {"fingerprint": fingerprint, "body": body}
    log.info("student enrolled", extra={"fields": {"student_id": request.student_id,
                                                   "code": request.course_code, "key": idempotency_key}})
    try:  # tell other services, without waiting for them
        mid = publish("enrollment.created", {"student_id": request.student_id,
                                             "course_code": request.course_code,
                                             "request_id": request_id()})
        log.info("event published", extra={"fields": {"message_id": mid}})
    except Exception as error:  # the broker is down: the enrollment is saved anyway
        log.error("event NOT published", extra={"fields": {"error": type(error).__name__}})
    return body


@app.get("/students/{student_id}/schedule")
def schedule(student_id: str):
    codes = sorted(enrollments.get(student_id, set()))
    courses = [fetch_course(code) for code in codes]
    return {"student_id": student_id, "courses": courses}