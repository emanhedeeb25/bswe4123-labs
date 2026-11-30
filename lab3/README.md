# Lab 3: Two Services Talking over HTTP
Name:Eman Majed Hedeeb
University ID:120230612
Instructor: Dr.Israa Ferwana
*********
# Part B · Build the Enrollment Service
1. Where does the service get the address of the Courses Service, and what happens if the variable is not set?
COURSES_URL = os.getenv("COURSES_URL","http://localhost:8001")

The service gets the address from the COURSES_URL environment variable . if this variable is not set, it use the default address http://localhost:8001.
2. Which line makes the Enrollment Service a client of another service?
 The line courses_api = httpx.Client(base_url=COURSES_URL,time_out=TIMEOUT).
 makes the enrollment service a client of the courses service.

3. What does fetch_course return to the caller when the Courses Service is down, and when it is too slow?
 except httpx.......
when it is down,it raise HTTP 503 .
when it is too slow ,it raise HTTP 504 .
4. Why is it better to create courses_api once, at the top, than inside every function?
Because creating courses_api once allows the service to reuse the same HTTP client instead of creating a new one everytime.

**Experiment 1 · Two services working together**

# Q1/The status code of every step. Which request was rejected because the course was full?
**port 8001**
the status code were 200,200,201,409,201,409,201,201,404 and 200.
The second students enrollment request for BSWE4321 was rejected with the status code 409 because the course was full.
INFO:     127.0.0.1:57556 - "PUT /courses/BSWE4321 HTTP/1.1" 200 OK
INFO:     127.0.0.1:64248 - "PUT /courses/BSWE4123 HTTP/1.1" 200 OK
INFO:     127.0.0.1:54499 - "GET /courses/BSWE4321 HTTP/1.1" 200 OK
INFO:     127.0.0.1:65385 - "GET /courses/BSWE4321 HTTP/1.1" 200 OK
**port 8002**
INFO:     127.0.0.1:51261 - "GET /openapi.json HTTP/1.1" 200 OK
INFO:     127.0.0.1:49870 - "POST /enrollments HTTP/1.1" 201 Created
INFO:     127.0.0.1:65383 - "POST /enrollments HTTP/1.1" 409 Conflict
INFO:     127.0.0.1:59221 - "POST /enrollments HTTP/1.1" 201 Created
INFO:     127.0.0.1:61598 - "POST /enrollments HTTP/1.1" 201 Created
INFO:     127.0.0.1:56412 - "POST /enrollments HTTP/1.1" 404 Not Found

# Q2/For one enrollment, list every HTTP request that happened, from your browser to the Courses Service and back
1. The browser sends a POST request to enrollment service at /enrollment 
2. The enrollment service  send a GET request to the course service at /courses BSWE4321
3. The course service return the course details with status code 200.
4. The enrollment service check the course capacity and enroll student 
5. the enrollment service return status code 201 to the browser. 


**Experiment 2 · Configuration and an unavailable service**

{"courses_url":"http://localhost:8001","timeout_seconds":2.0}
{"courses_url":"http://localhost:9999","timeout_seconds":2.0}

# Q1/What did the Enrollment Service answer in steps 3 and 4? Was it still running?
step 3:
the enrollment service returned 504 in our test because the request timeout out.
INFO:     127.0.0.1:52195 - "POST /enrollments HTTP/1.1" 504 Gateway Timeout
step 4:
the enrollment service should return 503 when the course service is stopped.
yes, the enrollment service was still running because it handles the failure and return the HTTP error instead of crashing.

# Q2/Why is 503 a better answer for the client than a crash or a 500 error?
503 is better because it clearly tells the client the courses service is unavailable.the enrollment service can continue running and handling other requests instead of crashing.

# Phase 2 · Follow-up activity 
Experiment 3 · A slow service, and threads to the rescue
**Explain the two times. Why did the threads help so much here?**
schedule: status 200, 5 courses, took 2.55 s
**With Thread:**
schedule: status 200, 5 courses, took 0.57 s
Version of the schedule|COURSES_DELAY|Time measured|Time you expected (s)
One call after another | 0.5 |2.55|2.5
Parallel (threads)     |0.5  |0.57|0.5
# With threads, the five calls wait at the same time, so the total is about the time of one call. While one thread waits, the others can send their requests.
**Would threads help the same way if each call spent its time computing instead of waiting? Why?**
No. When a call is computing, it uses the CPU the whole time, so there is no waiting time to overlap. The threads would take turns on the CPU, so the total time would stay about the same as running them one after another, and could even be slightly worse because of the thread overhead. Threads help when the time is spent waiting (network, disk), not when it is spent computing.


  # Experiment 4 · How long should a client wait?
**The status code and the waiting time in steps 2 and 3**
step2/COURSE_TIMEOUT=1>>status code=504 ,delay time =1s.
step3/COURSE_TIMEOUT=1>>status code=201 ,delay time =3s.
**Which timeout is better for a student on registration day, and which is better for a background job thatprints transcripts at night? Explain the trade-off**
for a students a short time is better because student need quick response , The trade-off is a longer timeout gives the request more time to succeed,but it keep a system resourse wait longer .
# Challenge · Keep the schedule useful when a service fails
{
  "student_id": "120201234",
  "courses": [
    {
      "code": "BSWE2210",
      "title": "Course BSWE2210",
      "credits": 3,
      "capacity": 30
    },
    {
      "code": "BSWE3311",
      "title": "Course BSWE3311",
      "credits": 3,
      "capacity": 30
    },
    {
      "code": "BSWE3420",
      "title": "Course BSWE3420",
      "credits": 3,
      "capacity": 30
    },
    {
      "code": "BSWE4123",
      "title": "Course BSWE4123",
      "credits": 3,
      "capacity": 30
    },
    {
      "code": "BSWE4321",
      "title": "Course BSWE4321",
      "credits": 3,
      "capacity": 30
    }
  ],
  "partial": false
}
