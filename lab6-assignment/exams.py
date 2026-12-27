"""Lab Assignment 5 - exams: a command-line client for the Exams Office.

Examples:
    python exams.py rooms
    python exams.py schedule EX3001 BSWE4123 2027-02-01 9 11 40
    python exams.py show EX3001
    python exams.py schedule-batch exams.csv
Run  python exams.py -h  to see every command and option.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import uuid
from datetime import datetime

import httpx

SCHEDULER_URL = os.getenv("EXAMS_SCHEDULER_URL", "http://127.0.0.1:8001")
BOOKINGS_URL = os.getenv("EXAMS_BOOKINGS_URL", "http://127.0.0.1:8000")
TIMEOUT = float(os.getenv("EXAMS_TIMEOUT", "2.0"))
RETRIES = int(os.getenv("EXAMS_RETRIES", "3"))
LOG_FILE = os.getenv("EXAMS_LOG_FILE", "client.log")


def log(level: str, message: str, rid: str, **fields):
    """Write one JSON line to the client's log file, in the same format as the services."""
    entry = {"time": datetime.now().isoformat(timespec="milliseconds"), "level": level,
             "service": "client", "request_id": rid, "message": message, **fields}
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def call(method: str, url: str, body: dict | None = None, key: str | None = None):
    """Send one operation. Retry only when repeating it is safe. Returns (reply or None, request id).
    Safe = GET/PUT/DELETE are idempotent by definition; POST only when it carries an Idempotency-Key."""
    rid = uuid.uuid4().hex[:12]                 # one id for the operation, the same on every attempt
    headers = {"X-Request-ID": rid}
    if key:
        headers["Idempotency-Key"] = key        # the same key on every attempt
    safe = method in ("GET", "PUT", "DELETE") or key is not None
    attempts = RETRIES if safe else 1
    path = "/" + url.split("//", 1)[1].split("/", 1)[1]
    start = time.perf_counter()
    for attempt in range(1, attempts + 1):
        try:
            reply = httpx.request(method, url, json=body, headers=headers, timeout=TIMEOUT)
            if reply.status_code < 500:         # a definite answer: success, or 4xx
                log("INFO", "request", rid, method=method, path=path, status=reply.status_code,
                    attempts=attempt, replayed=reply.headers.get("Idempotent-Replayed") == "true",
                    duration_ms=round((time.perf_counter() - start) * 1000, 1))
                return reply, rid
            reason = f"status {reply.status_code}"
        except httpx.TimeoutException:
            reason = "timeout"
        except httpx.ConnectError:
            reason = "cannot connect"
        except httpx.RequestError as e:
            reason = type(e).__name__
        log("WARNING", "attempt failed", rid, attempt=attempt, reason=reason)
        if attempt < attempts:
            time.sleep(0.5 * 2 ** (attempt - 1))    # 0.5 s, 1 s, 2 s ...
    log("ERROR", "operation failed", rid, method=method, path=path, attempts=attempts,
        duration_ms=round((time.perf_counter() - start) * 1000, 1))
    return None, rid


def show_result(reply, rid: str, ok_text: str) -> bool:
    """Print one clear line for a person (plus every validation problem). True on success."""
    if reply is None:
        print(f"? UNKNOWN: no answer, the exam may or may not be booked. Check with 'show' before trying again.  [request {rid}]")
        return False
    if reply.status_code < 300:
        again = " (replayed: it was already done)" if reply.headers.get("Idempotent-Replayed") else ""
        print(f"OK {reply.status_code}  {ok_text}{again}  [request {rid}]")
        return True
    try:
        error = reply.json().get("error", {})
    except ValueError:
        error = {}
    print(f"X  {reply.status_code}  {error.get('message', reply.text)}  [request {rid}]")
    for d in error.get("details", []):
        print(f"      {d['field']}: {d['problem']}")
    return False


def make_key(exam_id: str) -> str:
    """A key that depends only on the exam id, so a second run of a file sends the SAME key."""
    return hashlib.sha256(f"exam:{exam_id}".encode()).hexdigest()[:32]


def to_int(text: str):
    """Numbers from a file: keep bad text as text, so the SERVER reports the validation problem."""
    try:
        return int(text)
    except ValueError:
        return text


def exam_body(exam_id, course, day, start, end, students) -> dict:
    return {"id": exam_id, "course_code": course, "day": day,
            "start_hour": to_int(start), "end_hour": to_int(end), "number_of_students": to_int(students)}


def cmd_rooms(args):
    reply, rid = call("GET", f"{BOOKINGS_URL}/rooms")
    if show_result(reply, rid, "rooms:"):
        for r in reply.json():
            print(f"   {r['id']}  {r['building']:<14} capacity {r['capacity']}")


def cmd_show(args):
    reply, rid = call("GET", f"{BOOKINGS_URL}/bookings/{args.exam_id}")
    if show_result(reply, rid, f"{args.exam_id} is booked:"):
        b = reply.json()
        print(f"   room {b['room_id']}  {b['date']}  {b['start_hour']}:00-{b['end_hour']}:00  ({b['purpose']})")


def cmd_schedule(args):
    key = None if args.no_key else (args.key or uuid.uuid4().hex)     # a new key for each command
    body = exam_body(args.exam_id, args.course, args.day, args.start, args.end, args.students)
    reply, rid = call("POST", f"{SCHEDULER_URL}/exams", body, key=key)
    ok = show_result(reply, rid, f"{args.exam_id} scheduled")
    if ok:
        print(f"   room {reply.json()['booked_room']['id']}")
    return ok


def cmd_schedule_batch(args):
    """Schedule every line of a CSV file. The key comes from the exam id: safe to run again."""
    with open(args.file, encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    results = {"new": 0, "replayed": 0, "rejected": 0, "unknown": 0}
    start_time = time.perf_counter()
    for n, line in enumerate(lines, 1):
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 6:
            print(f"[{n:>3}/{len(lines)}] bad line (needs 6 columns): {line}")
            results["rejected"] += 1
            continue
        exam_id = parts[0]
        key = None if args.no_key else make_key(exam_id)
        reply, rid = call("POST", f"{SCHEDULER_URL}/exams", exam_body(*parts), key=key)
        if reply is None:
            results["unknown"] += 1
        elif reply.headers.get("Idempotent-Replayed"):
            results["replayed"] += 1
        elif reply.status_code < 300:
            results["new"] += 1
        else:
            results["rejected"] += 1
        status = reply.status_code if reply is not None else "???"
        note = ""
        if reply is not None and reply.status_code >= 400:
            note = "  " + reply.json().get("error", {}).get("message", "")
        print(f"[{n:>3}/{len(lines)}] {exam_id} -> {status}{note}  [request {rid}]", flush=True)
    print(f"\n{results}  in {time.perf_counter() - start_time:.1f} s")
    return results["unknown"] == 0


parser = argparse.ArgumentParser(prog="exams", description="Client for the Exams Office")
sub = parser.add_subparsers(required=True)

p = sub.add_parser("rooms", help="list the rooms")
p.set_defaults(func=cmd_rooms)

p = sub.add_parser("show", help="show the booking of one exam")
p.add_argument("exam_id")
p.set_defaults(func=cmd_show)

p = sub.add_parser("schedule", help="schedule one exam")
p.add_argument("exam_id"); p.add_argument("course"); p.add_argument("day")
p.add_argument("start"); p.add_argument("end"); p.add_argument("students")
p.add_argument("--no-key", action="store_true", help="send no Idempotency-Key (and so never retry)")
p.add_argument("--key", help="use this Idempotency-Key instead of a new one")
p.set_defaults(func=cmd_schedule)

p = sub.add_parser("schedule-batch", help="schedule every line of a CSV file")
p.add_argument("file")
p.add_argument("--no-key", action="store_true", help="send no keys (to see what goes wrong)")
p.set_defaults(func=cmd_schedule_batch)

if __name__ == "__main__":
    args = parser.parse_args()
    ok = args.func(args)
    sys.exit(0 if ok in (None, True) else 1)
