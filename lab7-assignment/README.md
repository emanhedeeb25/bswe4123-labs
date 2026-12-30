# Lab Assignment 7 - The Exam System in One Command

Name: Eman Majed Hedeeb  
University ID: 120230612  
Instructor: Dr Israa Ferwana

## Run it

Only Docker is needed.

```powershell
docker compose up --build -d
docker compose ps
docker compose run --rm client schedule-batch exams30.csv
```

- Exam Scheduler: http://localhost:8001/docs
- RabbitMQ page: http://localhost:15672 (user and password are in `.env`)

Nothing else is published on the host. Services reach each other as `room-booking`, `exam-scheduler` and `rabbitmq`. The only use of `127.0.0.1` is a health check asking its own container.

Start order: `room-booking` and `rabbitmq` become healthy, then `exam-scheduler` starts. `notifier` and `timetable` wait for `rabbitmq`.

`docker compose down` stops the system and keeps the data; `down -v` deletes it.

### Output of `docker compose ps`

```
NAME                           IMAGE                      COMMAND                  SERVICE          CREATED              STATUS                        PORTS
exam-system-exam-scheduler-1   exam-system:latest         "uvicorn exam_schedu…"   exam-scheduler   About a minute ago   Up 45 seconds (healthy)       0.0.0.0:8001->8001/tcp, [::]:8001->8001/tcp
exam-system-notifier-1         exam-system:latest         "python /app/notifie…"   notifier         About a minute ago   Up 45 seconds
exam-system-rabbitmq-1         rabbitmq:3.13-management   "docker-entrypoint.s…"   rabbitmq         About a minute ago   Up About a minute (healthy)   0.0.0.0:15672->15672/tcp, [::]:15672->15672/tcp
exam-system-room-booking-1     exam-system:latest         "uvicorn bookings_se…"   room-booking     About a minute ago   Up About a minute (healthy)
exam-system-timetable-1        exam-system:latest         "python /app/timetab…"   timetable        About a minute ago   Up 45 seconds
```

## About the measurements

Measured on my computer (Docker Desktop, Windows) with `python:3.12-slim` and `rabbitmq:3.13-management`, on 30 December 2026. The RabbitMQ outage in section 3 was tested only on a separate test machine with stand-in images.

## 1. Dockerfile

- `requirements.txt` is copied and installed before the code, so a code change reuses the library layer.
- `.dockerignore` excludes everything, then allows only the files the image needs.
- Our containers run as user 10001, RabbitMQ as `rabbitmq`.
- One image serves the two services, both consumers and the client.

| Measure | Result |
|---|---|
| Image size | 204 MB on disk (49.2 MB compressed) |
| Rebuild after changing one `.py` file | 7.2 s |

In a second rebuild after another change, the build output showed the libraries were not installed again:

```
#10 [5/6] RUN pip install --no-cache-dir -r requirements.txt
#10 CACHED
#11 [6/6] COPY *.py exams30.csv ./
#11 DONE 0.1s
```

## 2. Compose

See `compose.yaml`. Settings come from `.env` (example: `.env.example`).

## 3. Health and recovery

| Endpoint | Room Booking | Exam Scheduler |
|---|---|---|
| `/health/live` | 200 while the process answers | 200 while the process answers |
| `/health/ready` | 200 (no dependencies) | 503 if Room Booking is down; 200 `degraded` if only RabbitMQ is down |

The consumers have no health check: they serve no requests.

### Room Booking stopped (`docker compose stop room-booking`)

| What | Observed |
|---|---|
| `/health/live` | 200 `alive` |
| `/health/ready` | 503, `room_booking: down` |
| Docker status of the Scheduler | `unhealthy` (checked after 30 s) |
| `POST /exams` | 503 after 4 attempts (`ConnectTimeout`), about 11.5 s |
| Client (10 s timeout) | `UNKNOWN`: it gives up before the Scheduler answers |

```
"message": "giving up on room booking service", "attempts": 4, "reason": "ConnectTimeout"
"message": "request", "method": "POST", "path": "/exams", "status": 503, "duration_ms": 11526.4
```

After `docker compose start room-booking`, the Scheduler was `healthy` again when checked 23 s later, without being restarted, and EX9002 got 201.

**Problem found:** bookings are kept in memory, so the restart lost them. EX9001 had room A101 on 2027-05-01. After the restart, `show EX9001` answered 404, and EX9003 was booked into **the same room at the same time**. The system became healthy again, but its data did not recover.

### RabbitMQ stopped

The Scheduler stayed `healthy` (`degraded`) and still booked (201), but logged `event NOT published`. That event is not resent. The consumers retried after 1, 2, 4, 8, 16, then every 30 s, and reconnected by themselves once the broker was back (this can take up to 30 s).

## 4. Scaling

### 3 notifiers, 30 exams

```powershell
docker compose down -v
docker compose up --build -d --scale notifier=3
docker compose run --rm client schedule-batch exams30.csv
# wait about 10 s
docker compose exec -T notifier cut "-d " -f1 /data/outbox.log | Group-Object -NoElement
```

| Copy | Events handled | Emails (2 students each) |
|---|---|---|
| notifier 1 | 10 | 20 |
| notifier 2 | 10 | 20 |
| notifier 3 | 10 | 20 |
| Total | 30 | 60, no duplicates |

Log lines (the first event of each copy):

```
{"time": "2026-12-30T10:52:59.597", "level": "INFO", "service": "notifier-9f69f5fd5d30", "request_id": "-", "message": "handled", "message_id": "d0195c962ba64f04b96a077ffce31885", "exam_id": "EX3001", "attempt": 1}
{"time": "2026-12-30T10:52:59.669", "level": "INFO", "service": "notifier-a71a688557a9", "request_id": "-", "message": "handled", "message_id": "e13ebd6b6d314d59b41eb08648cb9454", "exam_id": "EX3002", "attempt": 1}
{"time": "2026-12-30T10:52:59.750", "level": "INFO", "service": "notifier-60d97d355a0e", "request_id": "-", "message": "handled", "message_id": "3193c2643224412ca0f642fa358318fe", "exam_id": "EX3003", "attempt": 1}
```

The next events were EX3004, EX3005 and EX3006, one for each copy in the same order.

All copies read one queue, and `prefetch_count=1` gives a copy its next message only after it acknowledged the last one. They share `notifier.db`, so a redelivered message is not emailed again. This works on one server; copies on several servers would need a shared database server.

### Can Room Booking run as 3 copies today? No.

```powershell
docker compose up -d --scale room-booking=3
Get-Content three_copies_test.py | docker compose exec -T exam-scheduler python -
```

| Test | Result |
|---|---|
| Book EX7001, then read it 30 times | 200: 9 times, 404: 21 times |
| Book 10 other exams into the same room and time | 8 got 409, **2 got 201** |

Log lines: three different copies each created a booking for room B205 on the same day and time.

```
room-booking-3  | {"time": "2026-12-30T10:54:21.519", "level": "INFO", "service": "bookings", "request_id": "a5f619eb88f6", "message": "booking created", "booking_id": "EX7001", "room_id": "B205", "date": "2027-07-01"}
room-booking-1  | {"time": "2026-12-30T10:54:21.903", "level": "INFO", "service": "bookings", "request_id": "e286a6d10258", "message": "booking created", "booking_id": "EX7101", "room_id": "B205", "date": "2027-07-01"}
room-booking-2  | {"time": "2026-12-30T10:54:21.955", "level": "INFO", "service": "bookings", "request_id": "373d9bb9e442", "message": "booking created", "booking_id": "EX7105", "room_id": "B205", "date": "2027-07-01"}
```

It starts and every copy is healthy, but each copy has its own `rooms` and `bookings`. Docker's DNS spreads requests over the copies, so the answer depends on which copy gets the call. The room was booked three times.

What would have to change:

1. Move rooms and bookings to one shared database, for example PostgreSQL, with a volume.
2. Let the database enforce the rules: a primary key on the booking id (keeps `PUT` idempotent) and an exclusion constraint on room and time range. A "read, then write" check in Python is not enough, because two requests can both pass it.
3. Make `/health/ready` check the database.

The Exam Scheduler also keeps `scheduled_exams` and the idempotency keys in memory, so it would need the same change before being scaled.

## Changes to the Lab 6 code

- `/health/live` and `/health/ready` in both services.
- `consumer.py`: reconnects with backoff and stops cleanly on SIGTERM.
- `notifier.py`: the default worker name is the host name. In containers every process has PID 1, so all copies would have had the same name.
- New: `Dockerfile`, `.dockerignore`, `compose.yaml`, `.env`, `requirements.txt`, `exams30.csv` (30 exams dated June 2027, so they are not "in the past" when you demonstrate), `three_copies_test.py`.