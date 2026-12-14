

# Lab Assignment 5 – A Safe Client for the Exams Office

Name: Eman Majed Hedeeb  
University ID: 120230612  
Instructor: Dr Israa Ferwana

## 1. Introduction

In this assignment I built a command-line client, `exams.py`, for the exams office. The client must be safe on a weak network: if a reply is lost, or if the client stops in the middle of a file, running it again should not book an exam twice. To support this, I added `Idempotency-Key` support to the Exam Scheduler Service, and the client sends the same key when retrying a request.

## 2. Files

| File | What it does |
|---|---|
| `bookings_service.py` | Room Booking Service (port 8000), same as Assignment 4 |
| `exam_scheduler_service.py` | Exam Scheduler Service (port 8001), with `Idempotency-Key` and the `LOSE_FIRST_REPLY` switch |
| `observability.py` | Request IDs, JSON logs and a common error format |
| `exams.py` | The command-line client: `rooms`, `show`, `schedule`, `schedule-batch` |
| `analyze_logs.py` | Reads the log files and prints p50/p95, request counts and the double-booking check |
| `exams.csv` | 36 exam rows: 31 valid exams, 2 with too many students, 2 invalid rows and 1 repeated exam ID with different data |

## 3. How to run

Open three terminals in the assignment folder.

Terminal 1 – Room Booking Service:

```powershell
$env:LOG_FILE="bookings.log"; python -m uvicorn bookings_service:app --port 8000 --no-access-log
```

Terminal 2 – Exam Scheduler Service (normal run):

```powershell
$env:LOG_FILE="scheduler.log"; python -m uvicorn exam_scheduler_service:app --port 8001 --no-access-log
```

For the lost-reply test, the scheduler was started with this command instead:

```powershell
$env:LOG_FILE="scheduler.log"; $env:LOSE_FIRST_REPLY="1"; python -m uvicorn exam_scheduler_service:app --port 8001 --no-access-log
```

Terminal 3 – Client and log analysis:

```powershell
python exams.py rooms
python exams.py schedule EX9001 BSWE4123 2027-04-01 9 11 40 --key test-key-001
python exams.py show EX9001
python exams.py schedule-batch exams.csv
python analyze_logs.py client.log scheduler.log bookings.log
python analyze_logs.py client.log scheduler.log bookings.log --id <request-id>
```

For an independent experiment, stop both services and start them again. The log files should also be kept separate for each experiment. Do not combine old log files with a new experiment when measuring its results.

## 4. How it works

**In the service:**

- For each `POST /exams`, the service creates a fingerprint (hash) of the request body.
- If an idempotency key was already used with the same body, the service returns the saved response instead of booking again. The response includes `Idempotent-Replayed: true`.
- If the same key is used with a different body, the service returns `422`.
- The idempotency-key check must happen before the normal “exam already scheduled” check. Otherwise, a retry after a lost reply could receive `409` instead of the saved response.
- Only successful `201` responses are saved; failed requests can be tried again.

**In the client:**

- Each operation has a request ID and an idempotency key. The same values are reused for retries.
- The client retries `GET` and `PUT`. It retries `POST` only when a key is provided.
- If no response arrives, the client can report `UNKNOWN`, because the exam may have been booked even though its reply was lost.
- For `schedule-batch`, the key is based on the exam ID so that the same CSV row uses the same key when the batch is run again.
- The client writes JSON records to `client.log`, using the request ID that is also recorded by the services.

## 5. Experiment 1 – Testing the idempotency key on one exam

The following are the results recorded in the terminal output.

| Command / test | Actual terminal result |
|---|---|
| `python exams.py rooms` | `OK 200`; rooms listed: A101 (capacity 20), B205 (capacity 30), C301 (capacity 100) |
| Schedule EX9001 for 40 students with `--key test-key-001` | `OK 201 EX9001 scheduled`; room C301 |
| Repeat the same command with the same key and same data | `OK 201`; response says `replayed: it was already done`; room C301 |
| Use the same key with 55 students | `422 This Idempotency-Key was already used for a different request` |
| `python exams.py show EX9001` | `OK 200`; EX9001 is booked in C301 on 2027-04-01 from 9:00 to 11:00 |
| Send the same exam without an idempotency key (`--no-key`) | `409 This exam has already been scheduled` |

**Result:** This test demonstrates that the same key and same request return the saved response, while reusing the key with different data is rejected. A request without the key receives the normal already-scheduled response.

## 6. Experiment 2 – Stopping the batch and running it again

The batch was started with:

```powershell
python exams.py schedule-batch exams.csv
```
(.venv) PS C:\Users\HP\bswe4123-labs\lab5-assignment> python exams.py schedule-batch exams.csv
[  1/36] EX3001 -> 201  [request bff0760095ea]
[  2/36] EX3002 -> 201  [request dd3fbf308ca6]
[  3/36] EX3003 -> 201  [request 487cd5910125]
[  4/36] EX3004 -> 201  [request f45722a9301a]
[  5/36] EX3005 -> 201  [request 45a3cd674c38]
[  6/36] EX3006 -> 201  [request a67fdade0639]
[  7/36] EX3007 -> 201  [request 26a0591ec7fc]
[  8/36] EX3008 -> 201  [request a6d756d2dd9b]
[  9/36] EX3009 -> 201  [request ee94f9ca80ab]
[ 10/36] EX3010 -> 201  [request 2b3ceaa4cfcf]
[ 11/36] EX3011 -> 201  [request 60d05225ffe5]
[ 12/36] EX3012 -> 201  [request 782e2088a6d3]
[ 13/36] EX3013 -> 201  [request cf156d1fd040]
[ 14/36] EX3014 -> 201  [request 3eb391b057eb]
[ 15/36] EX3015 -> 201  [request dfa2b914af0e]
[ 16/36] EX3016 -> 201  [request 5f81fddbb104]
[ 17/36] EX3017 -> 201  [request db4f9a03307b]
[ 18/36] EX3018 -> 201  [request 8bd7019faccb]
[ 19/36] EX3019 -> 201  [request 9d9d38eb6a7a]
[ 20/36] EX3020 -> 201  [request 91e28a7cdacc]
[ 21/36] EX3021 -> 201  [request 8d00054f7008]
[ 22/36] EX3022 -> 201  [request f57d831f83bb]
[ 23/36] EX3023 -> 201  [request fb0ec4b30764]
[ 24/36] EX3024 -> 201  [request 8049b689efcd]
[ 25/36] EX3025 -> 201  [request e78236755a56]
[ 26/36] EX3026 -> 201  [request 9383b37c106e]
[ 27/36] EX3027 -> 201  [request 926b89c691eb]
[ 28/36] EX3028 -> 201  [request 6c9b43199d0e]
[ 29/36] EX3029 -> 201  [request 688e7bcbf377]
[ 30/36] EX3030 -> 201  [request 96bac5184e0b]
[ 31/36] EX3031 -> 201  [request a4e883266556]
[ 32/36] EX3101 -> 409  No suitable room available  [request 544a3129b5cc]
[ 33/36] EX3102 -> 409  No suitable room available  [request 99b1846f87eb]
[ 34/36] EX3103 -> 422  The request is not valid  [request 2a4a814848a0]
[ 35/36] EX3104 -> 422  The request is not valid  [request ba18fee53851]
[ 36/36] EX3003 -> 422  This Idempotency-Key was already used for a different request  [request a21dd419a139]

- 19 + 12 = 31, which is the number of good exams in the file. Each exam was booked once.
- In run B the 19 exams that were already done were answered from the saved replies, so nothing was booked again.
- The 5 rejected lines are always the same: 2 × `409 No suitable room available` (150 and 200 students, the biggest room has 100 seats), 2 × `422 The request is not valid` (end hour before start hour, and the date 2027-02-30 that does not exist), and 1 × `422 This Idempotency-Key was already used for a different request` (EX3003 appears twice with different data).
- Double-booking check from `analyze_logs.py`: `bookings created: 31 exams; exams booked more than once: 0`.

The run was stopped with `Ctrl+C` after 19 exams, and the same batch command was run again. The captured terminal summary for the resumed run was:

| Run | new | replayed | rejected | unknown |
|---|---:|---:|---:|---:|
| A. First run, before it was stopped | 19 exams had been processed before the interruption; a separate summary line for this partial run was not captured in the provided terminal output |
| B. Resumed run | 12 | 19 | 5 | 0 |

The summary printed for Run B was:

```text
{'new': 12, 'replayed': 19, 'rejected': 5, 'unknown': 0} in 22.8 s
```

The five rejected rows were:

- Two `409 No suitable room available` responses (150 and 200 students; the largest room has 100 seats).
- Two `422 The request is not valid` responses (an end hour before the start hour, and the invalid date `2027-02-30`).
- One `422 This Idempotency-Key was already used for a different request` response because EX3003 appears twice with different data.

The log analysis captured after the stop-and-resume run reported:

```text
client POST /exams: 55 answered, 0 UNKNOWN (no answer)
status codes: {201: 50, 409: 2, 422: 3}
answers replayed by the service: 19
operations with at least one failed attempt: 0

bookings created: 31 exams; exams booked more than once: 0
```

**Result:** The resumed batch reported 19 replayed responses and 12 new bookings. The log analysis showed 31 bookings and no exam booked more than once. The first-run partial summary was not separately captured, so the Run A row above records only the 19 processed exams stated in the experiment notes.

**Note about another batch run in the terminal file:** A later batch execution reported `new: 31, replayed: 0, rejected: 5, unknown: 0` and the subsequent analysis showed 31 exams booked more than once. That later output is not the successful stop-and-resume result above. It was recorded with accumulated log history and must not be used as proof that the resume test passed.

## 7. Experiment 3 – Testing the lost-first-reply setting

The terminal document labels the following run as the lost-first-reply experiment and states that the scheduler was started with `LOSE_FIRST_REPLY=1` on fresh services. The captured results, however, do not show the expected retry/replay behaviour.

The recorded batch summary was:

```text
{'new': 31, 'replayed': 0, 'rejected': 5, 'unknown': 0} in 39.0 s
```

The recorded double-booking check was:

```text
bookings created: 31 exams; exams booked more than once: 31
```

The analysis output also listed each of the 31 valid exam IDs as booked twice.

**Result:** This captured run did not demonstrate safe handling of lost replies. It reported zero replayed responses and 31 exams booked more than once. Therefore, these results must be reported as an unsuccessful or inconclusive lost-reply test, not as a successful idempotency demonstration. The terminal evidence provided does not establish why the duplicate bookings occurred.

## 8. Experiment 4 – Measuring scheduling time

The terminal document contains the following timing table:

| Seen by | Request | Count | p50 (ms) | p95 (ms) |
|---|---|---:|---:|---:|
| client | `POST /exams` | 91 | 1110.6 | 1280.0 |
| exam_scheduler | `POST /exams` | 91 | 814.1 | 964.2 |
| bookings | `PUT /bookings/{id}` | 62 | 2.1 | 3.1 |

The same analysis output also showed:

| Service | Request | Count | p50 (ms) | p95 (ms) |
|---|---|---:|---:|---:|
| bookings | `GET /bookings/{id}` | 66 | 0.9 | 1.7 |
| bookings | `GET /rooms` | 66 | 1.0 | 2.0 |

**Explanation of the measured differences:** The booking service's `PUT /bookings/{id}` median was 2.1 ms. The scheduler's `POST /exams` median was 814.1 ms, and the client's `POST /exams` median was 1110.6 ms. The client measurement is the closest to the time experienced by the user because it includes the request from the client's side, rather than only the time measured inside one service. However, because the logs were not isolated, these values should be treated as the observed measurements from that combined log output.

