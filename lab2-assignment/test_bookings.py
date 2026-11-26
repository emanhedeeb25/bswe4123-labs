import httpx
BASE_URL = "http://127.0.0.1:8000"

def show_result(name, response): print(f"{name}:{response.status_code}")


# Test 1: Create a room
room_data = {
    "id": "B205",
    "building": "Engineering",
    "capacity": 30
}

response = httpx.post(
    f"{BASE_URL}/rooms",
    json=room_data
)

show_result("Create room", response)


# Test 2: Create a duplicate room

response = httpx.post(
    f"{BASE_URL}/rooms",
    json=room_data
)	

show_result("Duplicate room", response)

# Test 3: List all rooms

response = httpx.get(f"{BASE_URL}/rooms")

show_result("List rooms", response)

# Test 4: Get an existing room
response = httpx.get(f"{BASE_URL}/rooms/B205")

show_result("Get room", response)

# Test 5: Get a non-existing room

response = httpx.get(f"{BASE_URL}/rooms/XYZ999")
show_result("Room not found" , response)

# Test 6: Create a room with invalid data

invalid_room = {
    "id": "B300",
    "building": "Engineering" ,
    "capacity": 0
}

response = httpx.post(
    f"{BASE_URL}/rooms",
    json=invalid_room
)

show_result("Invalid room data", response)

# Test 7: Create a booking
booking_data = {
    "room_id": "B205",
    "date": "2026-12-01",
    "start_hour": 10,
    "end_hour": 12,
    "purpose": "Study group"
}

response = httpx.put(
    f"{BASE_URL}/bookings/BK001",
    json=booking_data
)

show_result("Create booking", response)


# Test 8: Send the same booking again
response = httpx.put(
    f"{BASE_URL}/bookings/BK001",
    json=booking_data
)
show_result("Repeat same booking", response)

# Test 17: Verify the booking was not duplicated
response = httpx.get(f"{BASE_URL}/bookings/BK001")
show_result("Verify booking",response)
if response.status_code == 200 and response.json() == booking_data:
    print("Idempotency check: Passed")
else:
    print("Idempotency check: Failed")


# Test 16: Same booking ID with different data
different_booking = {
    "room_id": "B205",
    "date": "2026-12-01",
    "start_hour": 10,
    "end_hour": 12,
    "purpose": "Different purpose"
}

response = httpx.put(
    f"{BASE_URL}/bookings/BK001",
    json=different_booking
)

show_result("Same ID with different data", response)


# Test 9: Booking a non-existing room
invalid_room_booking = {
    "room_id": "XYZ999",
    "date": "2026-12-01",
    "start_hour": 13,
    "end_hour": 15,
    "purpose": "Meeting"
}

response = httpx.put(
    f"{BASE_URL}/bookings/BK002",
    json=invalid_room_booking
)

show_result("Booking with unknown room", response)
# Test 10: Create an overlapping booking
overlapping_booking = {
    "room_id": "B205",
    "date": "2026-12-01",
    "start_hour": 11,
    "end_hour": 13,
    "purpose": "Another study group"
}

response = httpx.put(
    f"{BASE_URL}/bookings/BK003",
    json=overlapping_booking
)
show_result("Overlapping booking", response)

# Test 11: Create a booking with invalid data
invalid_booking = {
    "room_id": "B205",
    "date": "2026-12-01",
    "start_hour": 14,
    "end_hour": 12,
    "purpose": "Meeting"
}

response = httpx.put(
    f"{BASE_URL}/bookings/BK004",
    json=invalid_booking
)

show_result("Invalid booking data", response)


# Test 12: Get an existing booking
response = httpx.get(
    f"{BASE_URL}/bookings/BK001"
)

show_result("Get booking", response)


# Test 13: Get a non-existing booking
response = httpx.get(
    f"{BASE_URL}/bookings/BK999"
)

show_result("Booking not found", response)

# Test 14: Cancel an existing booking
response = httpx.delete(
    f"{BASE_URL}/bookings/BK001"
)

show_result("Cancel booking", response)





# Test 15: Cancel a non-existing booking
response = httpx.delete(
    f"{BASE_URL}/bookings/BK999"
)

show_result("Cancel non-existing booking", response)




