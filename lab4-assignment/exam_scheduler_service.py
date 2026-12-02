
"""Lab Assignment 4 - Exam Scheduler Service: validation, one error format, JSON logs,
request ids passed to the Room Booking Service, and the right status code for each failure."""

import asyncio
import datetime as dt
import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from observability import request_id, setup

app = FastAPI(title="Exam Scheduler Service")
log = setup(app, "exam_scheduler")

ROOM_BOOKING_URL = os.getenv("ROOM_BOOKING_URL", "http://127.0.0.1:8000")
TIMEOUT = float(os.getenv("TIMEOUT", "2"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

scheduled_exams = {}


class Exam(BaseModel):
    id: str = Field(pattern=r"^EX\d{4}$", examples=["EX0001"])
    course_code: str = Field(pattern=r"^[A-Z]{4}\d{4}$", examples=["BSWE4123"])
    day: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", examples=["2026-12-10"])
    start_hour: int = Field(ge=8, le=20)
    end_hour: int = Field(ge=8, le=20)
    number_of_students: int = Field(ge=1, le=500)

    @field_validator("day")
    @classmethod
    def day_not_in_past(cls, value):
        try:
            day = dt.date.fromisoformat(value)
        except ValueError:
            raise ValueError("the day is not a real calendar date")
        if day < dt.date.today():
            raise ValueError("the day must not be in the past")
        return value

    @field_validator("end_hour")
    @classmethod
    def end_after_start(cls, value, info):
        start = info.data.get("start_hour")
        if start is not None and value <= start:
            raise ValueError("end_hour must be after start_hour")
        return value


@app.get("/config")
def get_config():
    return {
        "room_booking_url": ROOM_BOOKING_URL,
        "timeout": TIMEOUT,
        "max_retries": MAX_RETRIES,
    }


async def send_request(method, url, json_data=None):
    """Call the Room Booking Service. Retry timeouts, connection errors and 5xx answers.

    The same X-Request-ID is sent on every attempt, so one id leads to every log line.
    After the last attempt the failure becomes 503 (cannot be reached), 504 (too slow)
    or 502 (it answered with an error)."""
    headers = {"X-Request-ID": request_id()}

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        for attempt in range(1, MAX_RETRIES + 2):
            try:
                response = await client.request(method, url, json=json_data, headers=headers)
                if response.status_code < 500:
                    return response  # 2xx, 4xx: a definite answer, never retried
                reason = f"status {response.status_code}"
                failure = (502, "The Room Booking Service answered with an error")
            except (httpx.ConnectError, httpx.ConnectTimeout) as e:
                reason = type(e).__name__
                failure = (503, "The Room Booking Service cannot be reached")
            except httpx.TimeoutException as e:
                reason = type(e).__name__
                failure = (504, "The Room Booking Service is too slow")
            except httpx.RequestError as e:
                reason = type(e).__name__
                failure = (503, "The Room Booking Service cannot be reached")

            if attempt > MAX_RETRIES:
                log.error("giving up on room booking service", extra={"fields": {
                    "method": method, "url": url, "attempts": attempt, "reason": reason}})
                raise HTTPException(*failure)

            wait = 0.5 * (2 ** (attempt - 1))
            log.warning("retrying room booking service", extra={"fields": {
                "method": method, "url": url, "attempt": attempt,
                "max_retries": MAX_RETRIES, "reason": reason, "wait_s": wait}})
            await asyncio.sleep(wait)


def create_booking_data(exam, room_id):
    return {
        "room_id": room_id,
        "date": exam.day,
        "start_hour": exam.start_hour,
        "end_hour": exam.end_hour,
        "purpose": f"Exam {exam.course_code}",
    }


async def get_available_rooms(exam):
    response = await send_request("GET", f"{ROOM_BOOKING_URL}/rooms")

    if response.status_code != 200:
        raise HTTPException(502, "The Room Booking Service returned an unexpected response")

    rooms = response.json()
    suitable_rooms = [room for room in rooms if room["capacity"] >= exam.number_of_students]
    suitable_rooms.sort(key=lambda room: room["capacity"])
    return suitable_rooms


@app.post("/exams", status_code=201)
async def create_exam(exam: Exam):
    exam_data = exam.model_dump()

    if exam.id in scheduled_exams:
        raise HTTPException(409, "This exam has already been scheduled")

    existing_booking = await send_request("GET", f"{ROOM_BOOKING_URL}/bookings/{exam.id}")

    if existing_booking.status_code == 200:
        scheduled_exams[exam.id] = exam_data
        raise HTTPException(409, "This exam has already been booked")

    if existing_booking.status_code != 404:
        raise HTTPException(502, "The Room Booking Service returned an unexpected response")

    rooms = await get_available_rooms(exam)

    if not rooms:
        log.info("no room large enough", extra={"fields": {
            "exam_id": exam.id, "students": exam.number_of_students}})
        raise HTTPException(409, "No suitable room available")

    for room in rooms:
        booking_data = create_booking_data(exam, room["id"])
        response = await send_request("PUT", f"{ROOM_BOOKING_URL}/bookings/{exam.id}", booking_data)

        if response.status_code == 409:
            continue  # this room is taken at that time: try the next one

        if response.status_code in (200, 201):
            scheduled_exams[exam.id] = exam_data
            log.info("exam booked", extra={"fields": {"exam_id": exam.id, "room_id": room["id"]}})
            return {
                "exam_id": exam.id,
                "course_code": exam.course_code,
                "booked_room": room,
                "booking": response.json(),
            }

        raise HTTPException(502, "The Room Booking Service returned an unexpected response")

    log.info("no free room", extra={"fields": {"exam_id": exam.id}})
    raise HTTPException(409, "No free room available for this exam time")

