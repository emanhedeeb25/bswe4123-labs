# Lab 4: Validation, Error Handling and Logging
Name:Eman Majed Hedeeb
University ID:120230612
Instructor: Dr.Israa Ferwana
# Phase 1 · In the lab session
1. Why does the middleware reuse the X-Request-ID it receives instead of always making a new id?
The enrollment service sends arequest id to the course service in thr X-Request-ID header.if the courses service made a new id every time ,one user request would have a different id in each service ,and we could not connect their log lines. By reusing received id , the same id follows the request through every servicer, so one search finds all its lines in all the logs .A new id is created only when the request arrives without one.
2. Why is the request id kept in a ContextVar and not in a normal global variable? (Think of 50 requests
served at the same time.)
A service handles many request at the same time . A normal global variable shared by all of them , so request B could overwrite the id of request A , and A logs lines would show B id .A ContextVar keeps a separate value for each request ,so every request sees only its own id , even request are served at once.
3. For an unexpected crash, the client receives only “Internal server error”, while the log keeps the details.
Why?
the details of crach can reveal how the system is built , which is a security risk. the developer needs the details , so they are written to the log .the client stil get the request id in the answer .
4. What do a 404, a 409 and a 422 answer have in common now?
they all have the same JSON shape{error, status,message ,request id } ,the 404 also add a details when the field and the problem , so a client needs only one pease of code to read any error.
# Part B · Update the two services
**Experiment 1 · Validation and one error format**
|Case|Status|Message (or field and problem)|Client’s fault?|
[create a valid course|200|the course was saved and returned |No]
[lower-case course code |422|code:string should match pattern ^[A-Z]{4}\\d{4}$ |Yes]
[three problems at once |422|title :at least 3 characters; credits:<=4; capacity:field required|Yes]
[course that does not exist |404|course BSWE9999 not found |Yes]
[route that does not exist |404|Not Found |yes]
[student id too short|422|student_id:string should match pattern ^\\d{9}$|Yes]
[valid enrollment|201| the student and the course werw returned|No]
[course is now full|409|the course is full|neither ]

**************************************************************
1. How many problems did the service report for “three problems at once”? Why is it better to report all of
them in one answer?
the service reported three problem :title/too short,credit/more than four,capacity/missing.
reporting all of them at once let the client fix everything in one try.if the service reported only the first problem ,the client would need a new request for each one.
2.  Where do the rules you added appear? Who benefits from that?
The rule appears as constraints on each field in the schema , the pattern for code,minimum and maximum for title,limits for credit and capacity.the developer who write client benifit ,because they can read the contract without reading the code and the documentation nevers get out of date.
3. Find the line 422 in the terminal of the Courses Service. Which fields does it have?
```
{"time": "2026-12-01T14:25:01.019", "level": "INFO", "service": "courses", "request_id": "b90495658984", "message": "request", "method": "POST", "path": "/courses", "status": 422, "duration_ms": 2.4}
```
The line has the time ,the level,the service name,request id ,the message, the method ,the path,the status 402 and the duration .

# Experiment 2 · Follow one request across two services
1. Copy the log lines of your request from both services, in time order. Draw the path of the request: client
→ Enrollment → Courses → Enrollment → client, and write the status and the duration of each hop.
status 201 • X-Request-ID lab4-eman-1
{"student_id":"120201111","course":{"code":"BSWE4321","title":"Distributed Software Systems","credits":2,"capacity":40}}
{"time": "2026-12-01T15:15:19.432", "level": "INFO", "service": "courses", "request_id": "lab4-eman-1", "message": "request", "method": "GET", "path": "/courses/BSWE4321", "status": 200, "duration_ms": 2.0}
{"time": "2026-12-01T15:15:19.436", "level": "INFO", "service": "enrollment", "request_id": "lab4-eman-1", "message": "request", "method": "POST", "path": "/enrollments", "status": 201, "duration_ms": 2021.0}
 **x-request-id: 39e3ea918006**
{"time": "2026-12-01T15:20:25.152", "level": "INFO", "service": "enrollment", "request_id": "39e3ea918006", "message": "called courses service", "code": "BSWE4321", "status": 200, "duration_ms": 2015.1}
{"time": "2026-12-01T15:20:25.153", "level": "INFO", "service": "enrollment", "request_id": "39e3ea918006", "message": "student enrolled", "student_id": "120205555", "code": "BSWE4321"}
{"time": "2026-12-01T15:20:25.154", "level": "INFO", "service": "enrollment", "request_id": "39e3ea918006", "message": "request", "method": "POST", "path": "/enrollments", "status": 201, "duration_ms": 2019.8}
{"time": "2026-12-01T15:20:25.151", "level": "INFO", "service": "courses", "request_id": "39e3ea918006", "message": "request", "method": "GET", "path": "/courses/BSWE4321", "status": 200, "duration_ms": 2.5}
2. Compare duration_ms of the request in the Enrollment Service with the one in the Courses Service.What is the rest of the time spent on?
The enrollment service took about 2019.8 ms ,but the courses service handeled the same request in only 2.5 ms .the rest abput 2s ,was spent between the two service ,in opening the connection to localhost and not in the code of either service.
3. Without the request id, how would you find the matching lines if 200 students enrolled in the same
second?
i would have to guess from the time and student id .with 200 request in the same second , the line of diffient request are mixed , and many lines do not contain the student id at all .
# Phase 2 · Follow-up activity 
# Experiment 3 · Logs as data: p50 and p95
(.venv) PS C:\Users\HP\bswe4123-labs\lab4> python load_test.py
status codes: {201: 86, 404: 14}
(.venv) PS C:\Users\HP\bswe4123-labs\lab4> python analyze_logs.py courses.log enrollment.log
410 log lines, 205 requests.
Requests by service and status:
  courses     200  91
  courses     404  14
  enrollment  201  86
  enrollment  404  14

  |service|request| count | p50| p95|
  |courses|GET /courses/{id}  |100 |211.1|238.1|
  |courses |PUT /courses/{id}  | 5|216.0|244.2|
  |enrollment | POST /enrollments|100 |216.5|242.6|

1. What do p50 and p95 mean? Why do engineers look at p95 and not only at the average?
p50 is the median response time:half of the requests were faster than this value and half were slower.p95 is the value that 95% of the request were faster than ,so only the slowest 5% took longer . the avarage can hide slow request , because many fast request pull it down .p95 shows what the unlucky users experience.
2. Why is the time of POST /enrollments always a little larger than the time of GET /courses/{{id}}?
POST /enrollments calls the courses service GET /courses/{{id}} inside its own handler . so its time includes the whole time of that call ,and then its own work:checking the capacity ,checking if the student is already enrolled ,saving the enrollment and logs . the GET in the courses service only has its own part .this is why POst is larger by the network time and the enrollment services own work.
3. How many requests ended with 404? Are they a problem of the service or of the clients?
14 request ended with 404 .They are the problem of the client ,not of the services .
# Experiment 4 · Diagnose a failure from the logs
1. Copy the lines of the failed request. Where did the failure start, and what did the Enrollment Service
answer its client?
```
2026-12-01T18:36:33.343  courses    ERROR   unhandled error              {'error': 'RuntimeError: simulated bug in the Courses Service'}
2026-12-01T18:36:33.343  courses    INFO    request                      {'method': 'GET', 'path': '/courses/BSWE4321', 'status': 500, 'duration_ms': 0.6}
2026-12-01T18:36:33.344  enrollment INFO    called courses service       {'code': 'BSWE4321', 'status': 500, 'duration_ms': 2.0}
2026-12-01T18:36:33.345  enrollment ERROR   unhandled error              {'error': "HTTPStatusError: Server error '500 Internal Server Error' for url 'http://127.0.0.1:8001/courses/BSWE4321'"}
2026-12-01T18:36:33.346  enrollment INFO    request                      {'method': 'POST', 'path': '/enrollments', 'status': 500, 'duration_ms': 4.1}
```
The failure started in the courses service :its log shows an ERROR line "unhandeled error"with RuntimeError;simulated bug in the courses service ,and the request ended with status 500. The Enrollment Services receive this 500, did not handle it  raise_for_status raised an exeption ,and logged its own "unhandeled error" its answered its client with 500 .
2. Is that answer honest? Which status code from the table on page 2 describes the situation better, and
why does the difference matter to a client that wants to retry?

No. The Enrollment Service has no bug; the problem is in another service. A 500 tells the client "a bug in this service", so the client may think the request itself or the Enrollment Service is broken. The better code is 502 Bad Gateway: the service it called gave a wrong answer. For a client that wants to retry, this matters: 502 says the failure is in a dependency, so another try can succeed if the Courses Service recovers (if the operation is safe to repeat), while a 500 suggests a bug that will probably repeat. It also tells the operators which service to look at. Care is needed with POST /enrollments: if the first try did succeed, a retry returns 409 "already enrolled".

******************

Requests by service and status:
  courses     200  62
  courses     404  13
  courses     500  30
  enrollment  201  57
  enrollment  404  13
  enrollment  500  30

Response time by service and path (ms):
  service     request                            count      p50      p95
  courses     GET /courses/{id}                    100      0.6      1.6
  courses     PUT /courses/{id}                      5      1.7      5.3
  enrollment  POST /enrollments                    100      3.3     10.4

Warnings and errors:
    60  unhandled error


# Challenge · A clearer Enrollment Service
1. Report upstream failures correctly
2.  Warn about slow calls. 
3. Bonus · threads and request ids.