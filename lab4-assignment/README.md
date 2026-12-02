
# Lab Assignment 4 – Making the Exam Scheduler Observable
Name: Eman Majed Hedeeb 
University ID: 120230612 
Instructor: Dr Israa Ferwana
## 1. Introduction

In this lab, i worked on improving the Exam Scheduler Service and the Room Booking Service.

The main goal was to make the services easier to monitor and more reliable by adding request IDs, JSON logging, input validation, error handling, and retry mechanisms.

## 2. Running the Services
 used two terminals to run the services.
**Room Booking Service:**```python -m uvicorn bookings_service:app --port 8000 --reload```

**Exam Scheduler Service:**

```bash
python -m uvicorn exam_scheduler_service:app --port 8001 --reload
```

accessed the API documentation using:http://127.0.0.1:8001/docs



## 3. Testing and Error Handling

i used Swagger to send different requests and observe the responses returned by the Exam Scheduler.

| Status Code | Description | Meaning |
|---|---|---|
| 201 | Created | The exam was created successfully |
| 409 | Conflict | A booking conflict occurred |
| 422 | Unprocessable Content | The input data was invalid |
| 502 | Bad Gateway | The booking service returned an error after retries |
| 503 | Service Unavailable | The booking service could not be reached |
| 504 | Gateway Timeout | The booking service did not respond in time |

### Examples from Our Tests

- **201:** A valid exam request was submitted successfully.
- **409:** A conflicting exam request was rejected.
- **422:** Invalid input data was rejected.
- **503:** The service returned an error when the Room Booking Service was unavailable.
- **504** The service did not respond in time.

INFO:     127.0.0.1:60564 - "POST /exams HTTP/1.1" 201 Created
INFO:     127.0.0.1:51937 - "POST /exams HTTP/1.1" 409 Conflict
INFO:     127.0.0.1:53374 - "POST /exams HTTP/1.1" 422 Unprocessable Content
INFO:     127.0.0.1:60124 - "POST /exams HTTP/1.1" 503 Service Unavailable
INFO:     127.0.0.1:60124 - "POST /exams HTTP/1.1" 504 Gateway Timeout 
## 4. Request IDs and JSON Logging

add the shared `observability.py` module to the services.
Each request received a unique request ID, which was included in the `X-Request-ID` response header.
 also observed structured JSON logs in the terminal. These logs included:

- Timestamp
- Service name
- Request ID
- HTTP method
- Request path
- Status code
- Request duration
This made it easier to follow requests and understand how the services handled errors.

{"time": "2026-12-01T22:19:53.260", "level": "INFO", "service": "exam_scheduler", "request_id": "b75f0d08d42b", "message": "request", "method": "POST", "path": "/exams", "status": 503, "duration_ms": 22574.5}
{"time": "2026-12-01T22:19:55.237", "level": "INFO", "service": "exam_scheduler", "request_id": "72cab775617c", "message": "request", "method": "POST", "path": "/exams", "status": 503, "duration_ms": 24549.0}

## 5. Retry Mechanism

tested the retry mechanism by observing the terminal logs.
The logs showed three retry attempts with increasing waiting times:

- retry 1/3 after 0.5 s
- retry 2/3 after 1.0 s
- retry 3/3 after 2.0 s

After the retry attempts failed, the service returned an error response.

## 6. Testing 50 Requests

I created a Python script called `test_lab4.py` to send 50 requests automatically to the Exam Scheduler API.
run the script using:```python test_lab4.py```

The first execution returned the following results:
POST /exams requests: 60
status codes: {201: 57, 502: 3}
succeeded on the first attempt of every call: 15
succeeded only after at least one retry:      42
retry lines in total: 89

POST /exams response time: p50 1360.3 ms, p95 5344.9 ms

Trail of request 1a2e12a165c5 (5 retries, then 201):
2026-12-02T17:09:40.705  bookings        ERROR    unhandled error                    {'error': 'RuntimeError: simulated bug in the Room Booking Service'}
2026-12-02T17:09:40.706  bookings        INFO     request                            {'method': 'GET', 'path': '/bookings/EX1033', 'status': 500, 'duration_ms': 0.7}
2026-12-02T17:09:40.708  exam_scheduler  WARNING  retrying room booking service      {'method': 'GET', 'url': 'http://127.0.0.1:8000/bookings/EX1033', 'attempt': 1, 'max_retries': 3, 'reason': 'status 500', 'wait_s': 0.5}
2026-12-02T17:09:41.236  bookings        ERROR    unhandled error                    {'error': 'RuntimeError: simulated bug in the Room Booking Service'}
2026-12-02T17:09:41.245  bookings        INFO     request                            {'method': 'GET', 'path': '/bookings/EX1033', 'status': 500, 'duration_ms': 10.3}
2026-12-02T17:09:41.262  exam_scheduler  WARNING  retrying room booking service      {'method': 'GET', 'url': 'http://127.0.0.1:8000/bookings/EX1033', 'attempt': 2, 'max_retries': 3, 'reason': 'status 500', 'wait_s': 1.0}
2026-12-02T17:09:42.277  bookings        ERROR    unhandled error                    {'error': 'RuntimeError: simulated bug in the Room Booking Service'}
2026-12-02T17:09:42.278  bookings        INFO     request                            {'method': 'GET', 'path': '/bookings/EX1033', 'status': 500, 'duration_ms': 1.2}
2026-12-02T17:09:42.282  exam_scheduler  WARNING  retrying room booking service      {'method': 'GET', 'url': 'http://127.0.0.1:8000/bookings/EX1033', 'attempt': 3, 'max_retries': 3, 'reason': 'status 500', 'wait_s': 2.0}
2026-12-02T17:09:44.294  bookings        INFO     request                            {'method': 'GET', 'path': '/bookings/EX1033', 'status': 404, 'duration_ms': 2.5}
2026-12-02T17:09:44.574  bookings        ERROR    unhandled error                    {'error': 'RuntimeError: simulated bug in the Room Booking Service'}
2026-12-02T17:09:44.574  bookings        INFO     request                            {'method': 'GET', 'path': '/rooms', 'status': 500, 'duration_ms': 0.7}
2026-12-02T17:09:44.576  exam_scheduler  WARNING  retrying room booking service      {'method': 'GET', 'url': 'http://127.0.0.1:8000/rooms', 'attempt': 1, 'max_retries': 3, 'reason': 'status 500', 'wait_s': 0.5}
2026-12-02T17:09:45.089  bookings        INFO     request                            {'method': 'GET', 'path': '/rooms', 'status': 200, 'duration_ms': 2.7}
2026-12-02T17:09:45.372  bookings        ERROR    unhandled error                    {'error': 'RuntimeError: simulated bug in the Room Booking Service'}
2026-12-02T17:09:45.372  bookings        INFO     request                            {'method': 'PUT', 'path': '/bookings/EX1033', 'status': 500, 'duration_ms': 0.7}
2026-12-02T17:09:45.374  exam_scheduler  WARNING  retrying room booking service      {'method': 'PUT', 'url': 'http://127.0.0.1:8000/bookings/EX1033', 'attempt': 1, 'max_retries': 3, 'reason': 'status 500', 'wait_s': 0.5}
2026-12-02T17:09:45.882  bookings        INFO     booking created                    {'booking_id': 'EX1033', 'room_id': 'C301', 'date': '2027-01-05'}
2026-12-02T17:09:45.884  bookings        INFO     request                            {'method': 'PUT', 'path': '/bookings/EX1033', 'status': 201, 'duration_ms': 3.4}
2026-12-02T17:09:45.887  exam_scheduler  INFO     exam booked                        {'exam_id': 'EX1033', 'room_id': 'C301'}
2026-12-02T17:09:45.888  exam_scheduler  INFO     request                            {'method': 'POST', 'path': '/exams', 'status': 201, 'duration_ms': 5444.8}
**This showed that the test script could not establish a connection to the service during that execution.**


