
"""Lab 4 - Campus Room Booking Service."""

import asyncio
import os
from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field, model_validator
from observability import setup, request_id

app = FastAPI(title="Campus Room Booking Service")

BOOKING_DELAY = float(os.getenv("BOOKING_DELAY", "0"))
SLOW_MS = float(os.getenv("SLOW_MS", "500"))

log = setup(app, "bookings")

@app.middleware("http")
async def slow_down(request: Request, call_next):

    if BOOKING_DELAY > 0:
        await asyncio.sleep(BOOKING_DELAY)

    return await call_next(request)

class Room(BaseModel):
    id: str = Field(
        min_length=2,
        examples=["B205"]
    )

    building: str = Field(
        min_length=1,
        examples=["Engineering"]
    )

    capacity: int = Field(
        ge=1,
        examples=[30]
    )


class Booking(BaseModel):
    room_id: str
    date: str = Field(
        examples=["2026-12-01"]
    )
    start_hour: int = Field(
        ge=8,
        le=20
    )
    end_hour: int = Field(
        ge=8,
        le=20
    )
    purpose: str = Field(
        min_length=1,
        examples=["Study group"]
    )

    @model_validator(mode="after")
    def check_hours(self):
        if self.end_hour <= self.start_hour:
            raise ValueError(
                "end_hour must be after start_hour"
            )

        return self

rooms: dict[str, Room] = {}
bookings: dict[str, Booking] = {}
for _room in [
    Room(
        id="A101",
        building="Engineering",
        capacity=20
    ),
    Room(
        id="B205",
        building="Engineering",
        capacity=30
    ),
    Room(
        id="C301",
        building="Science",
        capacity=100
    ),
]:
    rooms[_room.id] = _room

@app.post("/rooms", status_code=201)
def create_room(room: Room) -> Room:

    if room.id in rooms:
        log.warning(
            "room already exists",
            extra={
                "fields": {
                    "room_id": room.id
                }
            }
        )

        raise HTTPException(
            status_code=409,
            detail=f"Room {room.id} already exists"
        )

    rooms[room.id] = room

    log.info(
        "room created",
        extra={
            "fields": {
                "room_id": room.id,
                "capacity": room.capacity
            }
        }
    )

    return room


@app.get("/rooms")
def list_rooms() -> list[Room]:

    return list(rooms.values())


@app.get("/rooms/{room_id}")
def get_room(room_id: str) -> Room:

    if room_id not in rooms:
        raise HTTPException(
            status_code=404,
            detail=f"Room {room_id} not found"
        )

    return rooms[room_id]

@app.put("/bookings/{booking_id}", status_code=201)
def create_booking(
    booking_id: str,
    booking: Booking
) -> Booking:

    if booking_id in bookings:

        if bookings[booking_id] == booking:
            log.info(
                "existing booking returned",
                extra={
                    "fields": {
                        "booking_id": booking_id
                    }
                }
            )

            return bookings[booking_id]

        log.warning(
            "booking id already exists with different data",
            extra={
                "fields": {
                    "booking_id": booking_id
                }
            }
        )

        raise HTTPException(
            status_code=409,
            detail="Booking ID already exists with different data"
        )

    if booking.room_id not in rooms:
        raise HTTPException(
            status_code=404,
            detail=f"Room {booking.room_id} not found"
        )

    for existing in bookings.values():

        if (
            existing.room_id == booking.room_id
            and existing.date == booking.date
            and booking.start_hour < existing.end_hour
            and booking.end_hour > existing.start_hour
        ):

            log.warning(
                "booking overlap",
                extra={
                    "fields": {
                        "booking_id": booking_id,
                        "room_id": booking.room_id
                    }
                }
            )

            raise HTTPException(
                status_code=409,
                detail="Booking overlaps with an existing booking"
            )

    bookings[booking_id] = booking

    log.info(
        "booking created",
        extra={
            "fields": {
                "booking_id": booking_id,
                "room_id": booking.room_id,
                "date": booking.date
            }
        }
    )

    return booking


@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str) -> Booking:

    if booking_id not in bookings:
        raise HTTPException(
            status_code=404,
            detail=f"Booking {booking_id} not found"
        )

    return bookings[booking_id]


@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: str) -> Response:

    if booking_id not in bookings:
        raise HTTPException(
            status_code=404,
            detail=f"Booking {booking_id} not found"
        )

    del bookings[booking_id]

    log.info(
        "booking cancelled",
        extra={
            "fields": {
                "booking_id": booking_id
            }
        }
    )

    return Response(status_code=204)

