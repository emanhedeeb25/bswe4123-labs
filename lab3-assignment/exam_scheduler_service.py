
import os
import asyncio
import httpx

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="Exam Scheduler Service")

ROOM_BOOKING_URL = os.getenv(
    "ROOM_BOOKING_URL",
    "http://127.0.0.1:8000"
)

TIMEOUT = float(os.getenv("TIMEOUT", "2"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

scheduled_exams = {}


class Exam(BaseModel):
    id: str
    course_code: str
    day: str
    start_hour: int = Field(ge=8, le=20)
    end_hour: int = Field(ge=8, le=20)
    number_of_students: int = Field(gt=0)


@app.get("/config")
def get_config():
    return {
        "room_booking_url": ROOM_BOOKING_URL,
        "timeout": TIMEOUT,
        "max_retries": MAX_RETRIES
    }


async def send_request(method, url, json_data=None):
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        for attempt in range(MAX_RETRIES + 1):
            try:
                response = await client.request(
                    method,
                    url,
                    json=json_data
                )

                if response.status_code >= 500:
                    if attempt == MAX_RETRIES:
                        raise HTTPException(
                            status_code=503,
                            detail="Room Booking Service is unavailable"
                        )

                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue

                return response

            except httpx.RequestError:
                if attempt == MAX_RETRIES:
                    raise HTTPException(
                        status_code=503,
                        detail="Room Booking Service is unavailable"
                    )

                await asyncio.sleep(0.5 * (2 ** attempt))


def create_booking_data(exam, room_id):
    return {
        "room_id": room_id,
        "date": exam.day,
        "start_hour": exam.start_hour,
        "end_hour": exam.end_hour,
        "purpose": f"Exam {exam.course_code}"
    }


async def get_available_rooms(exam):
    response = await send_request(
        "GET",
        f"{ROOM_BOOKING_URL}/rooms"
    )

    if response.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail="Could not get rooms from Booking Service"
        )

    rooms = response.json()

    suitable_rooms = [
        room for room in rooms
        if room["capacity"] >= exam.number_of_students
    ]

    suitable_rooms.sort(
        key=lambda room: room["capacity"]
    )

    return suitable_rooms


@app.post("/exams", status_code=201)
async def create_exam(exam: Exam):

    if exam.end_hour <= exam.start_hour:
        raise HTTPException(
            status_code=422,
            detail="End hour must be after start hour"
        )

    exam_data = exam.model_dump()

    if exam.id in scheduled_exams:
        raise HTTPException(
            status_code=409,
            detail="This exam has already been scheduled"
        )

    existing_booking = await send_request(
        "GET",
        f"{ROOM_BOOKING_URL}/bookings/{exam.id}"
    )

    if existing_booking.status_code == 200:
        scheduled_exams[exam.id] = exam_data

        raise HTTPException(
            status_code=409,
            detail="This exam has already been booked"
        )

    if existing_booking.status_code != 404:
        raise HTTPException(
            status_code=503,
            detail="Could not check existing booking"
        )

    rooms = await get_available_rooms(exam)

    if not rooms:
        raise HTTPException(
            status_code=409,
            detail="No suitable room available"
        )

    for room in rooms:

        booking_data = create_booking_data(
            exam,
            room["id"]
        )

        response = await send_request(
            "PUT",
            f"{ROOM_BOOKING_URL}/bookings/{exam.id}",
            booking_data
        )

        if response.status_code == 409:
            continue

        if response.status_code in (200, 201):

            scheduled_exams[exam.id] = exam_data

            return {
                "exam_id": exam.id,
                "course_code": exam.course_code,
                "booked_room": room,
                "booking": response.json()
            }

        raise HTTPException(
            status_code=503,
            detail="Booking Service returned an unexpected response"
        )

    raise HTTPException(
        status_code=409,
        detail="No free room available for this exam time"
    )

