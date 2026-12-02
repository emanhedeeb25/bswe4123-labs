"""Lab Assignment 4 - read the JSON log files of both services and summarise POST /exams.

Usage:
    python analyze_logs.py scheduler.log bookings.log             # summary + one example trail
    python analyze_logs.py scheduler.log bookings.log --id <id>   # every line of one request
"""
import json
import statistics
import sys
from collections import Counter

args = sys.argv[1:]
wanted = None
if "--id" in args:
    wanted = args[args.index("--id") + 1]
    args = args[:args.index("--id")]

lines = []
for path in args:
    with open(path, encoding="utf-8") as f:
        for text in f:
            try:
                lines.append(json.loads(text))
            except json.JSONDecodeError:
                pass  # skip lines that are not JSON
lines.sort(key=lambda e: e["time"])


def show_trail(rid):
    """Print every line of one request, from both services, in time order."""
    for e in lines:
        if e.get("request_id") == rid:
            extra = {k: v for k, v in e.items()
                     if k not in ("time", "level", "service", "request_id", "message")}
            print(f'{e["time"]}  {e["service"]:<15} {e["level"]:<8} {e["message"]:<34} {extra}')


if wanted:
    show_trail(wanted)
    sys.exit()

posts = [e for e in lines
         if e["service"] == "exam_scheduler" and e["message"] == "request"
         and e["method"] == "POST" and e["path"] == "/exams"]
retry_lines = [e for e in lines if e["message"] == "retrying room booking service"]
retries_per_request = Counter(e["request_id"] for e in retry_lines)

print(f"POST /exams requests: {len(posts)}")
print("status codes:", dict(sorted(Counter(e["status"] for e in posts).items())))

after_retry = [e for e in posts if e["status"] == 201 and retries_per_request[e["request_id"]] > 0]
first_try = [e for e in posts if e["status"] == 201 and retries_per_request[e["request_id"]] == 0]
print(f"succeeded on the first attempt of every call: {len(first_try)}")
print(f"succeeded only after at least one retry:      {len(after_retry)}")
print(f"retry lines in total: {len(retry_lines)}")

times = [e["duration_ms"] for e in posts]
if len(times) >= 2:
    p50 = statistics.median(times)
    p95 = statistics.quantiles(times, n=20)[18]
    print(f"\nPOST /exams response time: p50 {p50:.1f} ms, p95 {p95:.1f} ms")

if after_retry:
    example = max(after_retry, key=lambda e: retries_per_request[e["request_id"]])
    rid = example["request_id"]
    print(f"\nTrail of request {rid} ({retries_per_request[rid]} retries, then {example['status']}):")
    show_trail(rid)
