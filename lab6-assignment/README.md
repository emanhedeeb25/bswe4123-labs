# Lab Assignment 6 – Exam Events for Everyone Who Needs Them

Name: Eman Majed Hedeeb  
University ID: 120230612  
Instructor: Dr Israa Ferwana

## 1. Introduction
When an exam is scheduled, the students of the course must be told, and the exams office keeps 
a timetable page that must show the new exam. Today the Exam Scheduler would have to call 
each of them and wait.
After a booking, the Exam Scheduler answers the office first and then publishes an event to the topic exchange `university`. A notifier and a timetable service consume it.

## 2. Files

| File | What it does |
|---|---|
| `bookings_service.py` | Room Booking Service (port 8000) |
| `exam_scheduler_service.py` | Exam Scheduler (port 8001), publishes the event after a booking |
| `messaging.py` | Exchanges, queues, retry and dead-letter queues, publishing |
| `consumer.py` | Shared rules: ack, retry, dead-letter |
| `notifier.py` | "Emails" the students (lines in `outbox.log`), skips handled messages |
| `timetable.py` | Keeps the exams per day in `timetable.json` |
| `exams.py`, `exams.csv` | The Lab 5 client and its exam file |
| `report.py` | The numbers for section 5 |
| `peek_dead.py` | Shows the dead-letter messages |
| `observability.py`, `analyze_logs.py` | From Labs 4 and 5 |

## 3. Reliability

- **No waiting:** publishing is a background task that runs after the reply.
- **Broker down:** the exam is still booked and the log keeps the event (`event NOT published`). It is not resent automatically.
- **Ack after the work:** a stopped worker's message is delivered again.
- **Retry:** a failed message waits 1 s, then 2 s, in a retry queue. The third failure moves it to `<queue>.dead`. A malformed message goes there at once.
- **Nothing twice:** the notifiers share handled message ids in `notifier.db`; the timetable saves them in the same file as its rows.

## 4. How to run (PowerShell, one terminal per block)

```powershell
docker run -d -p 5672:5672 rabbitmq:3
pip install -r requirements.txt
```
```powershell
$env:LOG_FILE="bookings.log"; python -m uvicorn bookings_service:app --port 8000 --no-access-log
```
```powershell
$env:LOG_FILE="scheduler.log"; python -m uvicorn exam_scheduler_service:app --port 8001 --no-access-log
```
```powershell
$env:WORKER="A"; $env:LOG_FILE="notifier-A.log"; $env:NOTIFY_FAIL_RATE="0.3"; python notifier.py
```
```powershell
$env:WORKER="B"; $env:LOG_FILE="notifier-B.log"; $env:NOTIFY_FAIL_RATE="0.3"; python notifier.py
```
```powershell
$env:LOG_FILE="timetable.log"; python timetable.py
```
```powershell
python exams.py schedule-batch exams.csv   # stop notifier B half way
python report.py                           # after the queues are empty
python peek_dead.py
```

Before a new run: restart the services, delete `*.log`, `notifier.db` and `timetable.json`, and start a new RabbitMQ container.

## 5. Results

| Measure | Value |
|---|---|
| Exams booked | 31 |
| Emails by notifier A / B (B stopped half way) | 50 / 10 (60 total, 0 duplicates) |
| Retries by A / B | 13 / 2 |
| Redelivered after B was stopped | 1 |
| In `exam.notifications.dead` | 1 (failed 3 times) |
| In `exam.timetable.dead` | 0 |
| Timetable rows | 31, every exam exactly once |

Each course has two students, so each handled event gives two emails.


## 6. Log lines of one retried event

This event failed two times and succeeded on the third attempt.

```
{"time": "2026-12-27T13:25:20.858", "level": "INFO", "service": "exam_scheduler", "request_id": "e1d1d672eac3", "message": "event published", "message_id": "fa2b099de4f74e56a50e58f8e6e08f4d", "exam_id": "EX3001"}
{"time": "2026-12-27T13:25:22.839", "level": "WARNING", "service": "notifier-A", "request_id": "-", "message": "failed, will retry", "reason": "mail server not answering", "wait_s": 1.0, "message_id": "fa2b099de4f74e56a50e58f8e6e08f4d", "exam_id": "EX3001", "attempt": 1}
{"time": "2026-12-27T13:25:25.999", "level": "WARNING", "service": "notifier-B", "request_id": "-", "message": "failed, will retry", "reason": "mail server not answering", "wait_s": 2.0, "message_id": "fa2b099de4f74e56a50e58f8e6e08f4d", "exam_id": "EX3001", "attempt": 2}
{"time": "2026-12-27T13:25:30.420", "level": "INFO", "service": "notifier-B", "request_id": "-", "message": "handled", "message_id": "fa2b099de4f74e56a50e58f8e6e08f4d", "exam_id": "EX3001", "attempt": 3}
```
