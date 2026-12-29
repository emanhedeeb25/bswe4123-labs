"""Lab 4 - Campus Room Booking Service."""
import asyncio
import datetime as dt
import os
import random
from typing import Annotated
from fastapi import FastAPI, HTTPException, Path, Request, Response
from pydantic import BaseModel, Field, field_validator
from observability import setup
app = FastAPI(title="Campus Room Booking Service")
BOOKING_DELAY = float(os.getenv("BOOKING_DELAY", "0"))
FAIL_RATE = float(os.getenv("BOOKING_FAIL_RATE", "0"))
@app.middleware("http")
async def slow_down_or_fail(request: Request, call_next):
    if BOOKING_DELAY > 0:
        await asyncio.sleep(BOOKING_DELAY)
    if random.random() < FAIL_RATE:
        raise RuntimeError("simulated bug in the Room Booking Service")
    return await call_next(request)
log = setup(app, "bookings")  # added last, so it runs first and sees every request
class Room(BaseModel):
    id: str = Field(min_length=2, examples=["B205"])
    building: str = Field(min_length=1, examples=["Engineering"])
    capacity: int = Field(ge=1, examples=[30])
class Booking(BaseModel):
    room_id: str = Field(pattern=r"^[A-Z]\d{3}$", examples=["B205"])
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", examples=["2026-12-05"])
    start_hour: int = Field(ge=8, le=20)
    end_hour: int = Field(ge=8, le=20)
    purpose: str = Field(min_length=1, examples=["Exam BSWE4123"])
    @field_validator("date")
    @classmethod
    def date_not_in_past(cls, value):
        try:
            day = dt.date.fromisoformat(value)
        except ValueError:
            raise ValueError("the date is not a real calendar date")
        if day < dt.date.today():
            raise ValueError("the date must not be in the past")
        return value
    @field_validator("end_hour")
    @classmethod
    def end_after_start(cls, value, info):
        start = info.data.get("start_hour")
        if start is not None and value <= start:
            raise ValueError("end_hour must be after start_hour")
        return value
rooms: dict[str, Room] = {}
bookings: dict[str, Booking] = {}
for _room in [
    Room(id="A101", building="Engineering", capacity=20),
    Room(id="B205", building="Engineering", capacity=30),
    Room(id="C301", building="Science", capacity=100),
]:
    rooms[_room.id] = _room
@app.get("/health/live")
def live():
    """The process runs and answers."""
    return {"status": "alive"}


@app.get("/health/ready")
def ready():
    """Everything is in memory, so there is nothing else to wait for."""
    return {"status": "ready", "rooms": len(rooms)}


@app.post("/rooms", status_code=201)
def create_room(room: Room) -> Room:
    if room.id in rooms:
        log.warning("room already exists", extra={"fields": {"room_id": room.id}})
        raise HTTPException(status_code=409, detail=f"Room {room.id} already exists")
    rooms[room.id] = room
    log.info("room created", extra={"fields": {"room_id": room.id, "capacity": room.capacity}})
    return room
@app.get("/rooms")
def list_rooms() -> list[Room]:
    return list(rooms.values())
@app.get("/rooms/{room_id}")
def get_room(room_id: str) -> Room:
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail=f"Room {room_id} not found")
    return rooms[room_id]
@app.put("/bookings/{booking_id}", status_code=201)
def create_booking(
    booking_id: Annotated[str, Path(pattern=r"^EX\d{4}$")],
    booking: Booking,
) -> Booking:
    if booking_id in bookings:
        if bookings[booking_id] == booking:
            log.info("existing booking returned", extra={"fields": {"booking_id": booking_id}})
            return bookings[booking_id]
        log.warning("booking id already exists with different data",
                    extra={"fields": {"booking_id": booking_id}})
        raise HTTPException(status_code=409,
                            detail="Booking ID already exists with different data")
    if booking.room_id not in rooms:
        raise HTTPException(status_code=404, detail=f"Room {booking.room_id} not found")
    for existing in bookings.values():
        if (
            existing.room_id == booking.room_id
            and existing.date == booking.date
            and booking.start_hour < existing.end_hour
            and booking.end_hour > existing.start_hour
        ):
            log.warning("booking overlap",
                        extra={"fields": {"booking_id": booking_id, "room_id": booking.room_id}})
            raise HTTPException(status_code=409,
                                detail="Booking overlaps with an existing booking")
    bookings[booking_id] = booking
    log.info("booking created", extra={"fields": {"booking_id": booking_id,
                                                  "room_id": booking.room_id,
                                                  "date": booking.date}})
    return booking
@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str) -> Booking:
    if booking_id not in bookings:
        raise HTTPException(status_code=404, detail=f"Booking {booking_id} not found")
    return bookings[booking_id]
@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: str) -> Response:
    if booking_id not in bookings:
        raise HTTPException(status_code=404, detail=f"Booking {booking_id} not found")
    del bookings[booking_id]
    log.info("booking cancelled", extra={"fields": {"booking_id": booking_id}})
    return Response(status_code=204)
