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

## About the measurements

The numbers below come from a test machine that could not download from Docker Hub. It used stand-in base images built from Ubuntu 24.04 (Python 3.12.3, RabbitMQ 3.12) in place of `python:3.12-slim` and `rabbitmq:3.13-management`. **Measure image size and rebuild time again on your computer** and fill in the last column.

## 1. Dockerfile

- `requirements.txt` is copied and installed before the code, so a code change reuses the library layer.
- `.dockerignore` excludes everything, then allows only the files the image needs.
- Our containers run as user 10001, RabbitMQ as `rabbitmq`.
- One image serves the two services, both consumers and the client.

| Measure | Test machine (stand-in base) | With python:3.12-slim |
|---|---|---|
| Image size | 254 MB (library layer 20.1 MB) | ______ |
| Rebuild after changing one `.py` file | 0.3 - 0.5 s, `pip install` CACHED | ______ |
| Rebuild with `--no-cache` | 6.1 s | ______ |

```powershell
docker image ls exam-system
Add-Content timetable.py "# test"
(Measure-Command { docker compose build }).TotalSeconds   # then remove the test line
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
| Docker status of the Scheduler | `unhealthy` after 14 s |
| `POST /exams` | 503 "cannot be reached", after 4 attempts (3.5 s) |
| Client with a 2 s timeout | `UNKNOWN`: it gives up before the Scheduler answers |

After `docker compose start room-booking` the Scheduler was `healthy` again in 5 s, with 0 restarts, and the next exam got 201.

**Problem found:** bookings are kept in memory, so the restart lost them. EX9001 had room A101 on 2027-05-01. After the restart, EX9001 was still "already scheduled" (409) in the Scheduler, Room Booking answered 404 for it, and EX9003 was booked into **the same room at the same time**. The system became healthy again, but its data did not recover.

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

All copies read one queue, and `prefetch_count=1` gives a copy its next message only after it acknowledged the last one. They share `notifier.db`, so a redelivered message is not emailed again. This works on one server; copies on several servers would need a shared database server.

### Can Room Booking run as 3 copies today? No.

```powershell
docker compose up -d --scale room-booking=3
Get-Content three_copies_test.py | docker compose exec -T exam-scheduler python -
```

| Test | Result |
|---|---|
| Book EX7001, then read it 30 times | 200: 12 times, 404: 18 times |
| Book 10 other exams into the same room and time | 8 got 409, **2 got 201** |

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
