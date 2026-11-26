Lab Assignment 2: Campus Room Booking Service

Name: Eman Majed Hedeeb
University ID: 120230612
Instructor: Dr Israa Ferwana

Step 1: API Design

Operation| Method| URI| Request body| Success| Errors
Create room| POST| /rooms| id, building, capacity| 201| 409, 422
List rooms| GET| /rooms| -| 200| -
Get one room| GET| /rooms/{room_id}| -| 200| 404
Create booking| PUT| /bookings/{booking_id}| room_id, date, start_hour, end_hour, purpose| 201| 404, 409, 422
Get booking| GET| /bookings/{booking_id}| -| 200| 404
Cancel booking| DELETE| /bookings/{booking_id}| -| 204| 404

Resources

The service uses two main resources:

- Room: Contains an ID, building name, and capacity.
- Booking: Contains a booking ID, room ID, date, start hour, end hour, and purpose.

Booking Conflict Rule

The overlap condition is:

"new_start < existing_end" and "new_end > existing_start"

For example, if an existing booking is from 10:00 to 12:00, a new booking from 12:00 to 13:00 is allowed because the bookings do not overlap.

A conflict occurs when a new booking overlaps an existing booking of the same room on the same date.

Why PUT Is Used for Creating Bookings

PUT is used because the booking ID is included in the URL. This makes the request idempotent, meaning that repeating the same request with the same booking ID does not create a duplicate booking.

If the same booking ID is sent again with the same data, the existing booking is returned, and no second booking is created.

Step 2: Implementation and Testing

The service was implemented using FastAPI and Pydantic. The client script "test_bookings.py" uses HTTPX to test the API operations and print their status codes.

Test Results

Create room: 201
Duplicate room: 409
List rooms: 200
Get room: 200
Room not found: 404
Invalid room data: 422
Create booking: 201
Repeat same booking: 201
Idempotency check: Passed
Same ID with different data: 409
Booking with unknown room: 404
Overlapping booking: 409
Invalid booking data: 422
Get booking: 200
Booking not found: 404
Cancel booking: 204
Cancel non-existing booking: 404

Idempotency Verification

The same booking request was sent twice using the same booking ID.

Both requests returned status code 201. The verification test confirmed that the original booking still exists with the same data.

Using PUT with a client-provided booking ID prevents creating a duplicate booking when the same request is repeated.
