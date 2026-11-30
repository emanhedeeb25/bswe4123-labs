

**Lab Assignment 3: The Exam Scheduler Service**
Name: Eman Majed Hedeeb University ID: 120230612 Instructor: Dr Israa Ferwana
********
I built an Exam Scheduler Service with FastAPI. It receives an exam (id, course code, day, start and end hour, number of students), asks the Room Booking Service for its rooms, picks the smallest room that is large enough and free at that time, and books it. If the Room Booking Service fails, the scheduler retries with exponential backoff.

Campus Room Booking Service (bookings_service.py)
8000
http://127.0.0.1:8000/docs
Exam Scheduler Service (exam_scheduler_service.py)
8001
http://127.0.0.1:8001/docs
Status codes of POST /exams: 201 room booked, 409 exam already scheduled or no free room large enough, 503 Room Booking Service cannot be reached.
INFO:     127.0.0.1:56310 - "GET /rooms HTTP/1.1" 200 OK
INFO:     127.0.0.1:56311 - "PUT /bookings/exam3 HTTP/1.1" 409 Conflict
INFO:     127.0.0.1:56312 - "PUT /bookings/exam3 HTTP/1.1" 201 Created
Settings are read from environment variables (PowerShell syntax):
Variable|Used by|Default|Meaning
BOOKING_DELAY|Room Booking Service|0|seconds to wait before every answer
ROOM_BOOKING_URL|Scheduler|http://127.0.0.1:8000|address of the Room Booking Service
TIMEOUT|Scheduler|2|seconds to wait for one call
MAX_RETRIES|Scheduler|3|maximum number of retries

# Retry test
I started the scheduler with MAX_RETRIES=6, stopped the Room Booking Service, sent POST /exams for a new exam, and started the Room Booking Service again while the scheduler was still retrying. I repeated it three times (exam10, exam11, exam12), starting the service again after a longer wait each time. The waits between retries were 0.5, 1, 2, 4, 8 and 16 seconds. Every request ended with 201 Created, and each exam was booked only once.
Log of the scheduler terminal:
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
GEThttp://127.0.0.1:8000/bookings/exam10:ConnectTimeout,retry 1/6 in 0.5s
INFO:     127.0.0.1:64413 - "POST /exams HTTP/1.1" 201 Created
GEThttp://127.0.0.1:8000/bookings/exam11:ConnectTimeout,retry 1/6 in 0.5s
GEThttp://127.0.0.1:8000/bookings/exam11:ConnectTimeout,retry 2/6 in 1.0s
GEThttp://127.0.0.1:8000/bookings/exam11:ConnectTimeout,retry 3/6 in 2.0s
INFO:     127.0.0.1:52343 - "POST /exams HTTP/1.1" 201 Created
GEThttp://127.0.0.1:8000/bookings/exam12:ConnectTimeout,retry 1/6 in 0.5s
GEThttp://127.0.0.1:8000/bookings/exam12:ConnectTimeout,retry 2/6 in 1.0s
GEThttp://127.0.0.1:8000/bookings/exam12:ConnectTimeout,retry 3/6 in 2.0s
GEThttp://127.0.0.1:8000/bookings/exam12:ConnectTimeout,retry 4/6 in 4.0s
GEThttp://127.0.0.1:8000/bookings/exam12:ConnectTimeout,retry 5/6 in 8.0s
GEThttp://127.0.0.1:8000/bookings/exam12:ConnectTimeout,retry 6/6 in 16.0s
INFO:     127.0.0.1:50436 - "POST /exams HTTP/1.1" 201 Created
The scheduler retries on a timeout, a connection error and a 5xx answer. It never retries a 404 or a 409.
# Why the booking request is safe to retry?
the booking request is safe to retry because the scheduler uses the exam ID as the booking ID.The put operation in the Room Booking service is idempotent: if a booking with the same data already exist,the service returns that booking instead of creating a new one. If the same ID arrive with different data, the service answer 409.this matter when a timeout happens after the booking was already created but before the scheduler received the response .when the scheduler sends the same PUT again, the room booking service find the existing booking and returns it so the exam is never booked twice.separately, before booking, the scheduler checks whether a booking with this id already exist ,which stop an exam that was already booked from being booked again.
the schedule does not retry a 404 ,409.these are the final answer,not a failures answer .
in retry test, the scheduler retried its calles to the room booking service 6 time while it was stopped and the exam was booked only once after it came back.

# Delay and timeout test
I added a delay to the Room Booking Service with BOOKING_DELAY, and measured POST /exams with time_test.py 
(.venv) PS C:\Users\HP\bswe4123-labs\lab3-assignment> python time_test.py t1 2026-12-10
201 2.10 s
(.venv) PS C:\Users\HP\bswe4123-labs\lab3-assignment>  python time_test.py t1 2026-12-11
201 4.31 s
(.venv) PS C:\Users\HP\bswe4123-labs\lab3-assignment> python time_test.py t1 2026-12-12
503 8.23 s

# BOOKING_DELAY (s)|TIMEOUT (s)|Status|Response| time
1|0.3|2|201|2.10 s
2|1|2|201|4.31 s
3|3|1|503|8.23 s

# Explanation and trade-off:
The result show that the response time grows with the delay of the Room Booking service .one POST /exam makes three call to it check the bboking ,get the rooms,book the room .



