"""Lab Assignment 5 - read the JSON log files of the client and both services.
Usage:
    python analyze_logs.py client.log scheduler.log bookings.log             # tables + checks
    python analyze_logs.py client.log scheduler.log bookings.log --id <id>   # every line of one request
"""
import json
import re
import statistics
import sys
from collections import Counter, defaultdict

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
    """Print every line of one request, from the client and both services, in time order."""
    for e in lines:
        if e.get("request_id") == rid:
            extra = {k: v for k, v in e.items()
                     if k not in ("time", "level", "service", "request_id", "message")}
            print(f'{e["time"]}  {e["service"]:<15} {e["level"]:<8} {e["message"]:<34} {extra}')


def percentiles(values):
    p50 = statistics.median(values)
    p95 = statistics.quantiles(values, n=20)[18] if len(values) >= 2 else values[0]
    return p50, p95


if wanted:
    show_trail(wanted)
    sys.exit()

# 1. One row per (service, method, path): how long each service says the request took.
groups = defaultdict(list)
for e in lines:
    if e["message"] == "request" and "duration_ms" in e:
        path = re.sub(r"EX\d{4}", "{id}", e["path"])          # /bookings/EX1001 -> /bookings/{id}
        groups[(e["service"], e["method"], path)].append(e["duration_ms"])

print(f'{"service":<16}{"request":<26}{"count":>6}{"p50 (ms)":>11}{"p95 (ms)":>11}')
for (service, method, path), times in sorted(groups.items()):
    p50, p95 = percentiles(times)
    print(f"{service:<16}{method + ' ' + path:<26}{len(times):>6}{p50:>11.1f}{p95:>11.1f}")

# 2. What the client saw for POST /exams.
client_posts = [e for e in lines if e["service"] == "client" and e["message"] == "request"
                and e["method"] == "POST" and e["path"] == "/exams"]
failed = [e for e in lines if e["service"] == "client" and e["message"] == "operation failed"]
print(f"\nclient POST /exams: {len(client_posts)} answered, {len(failed)} UNKNOWN (no answer)")
print("status codes:", dict(sorted(Counter(e["status"] for e in client_posts).items())))
print("answers replayed by the service:", sum(1 for e in client_posts if e.get("replayed")))
retried = Counter(e["request_id"] for e in lines
                  if e["service"] == "client" and e["message"] == "attempt failed")
print(f"operations with at least one failed attempt: {len(retried)}")

# 3. The check that matters: no exam may have two bookings.
created = Counter(e["booking_id"] for e in lines
                  if e["service"] == "bookings" and e["message"] == "booking created")
doubles = {k: v for k, v in created.items() if v > 1}
print(f"\nbookings created: {len(created)} exams; exams booked more than once: {len(doubles)} {doubles or ''}")

# 4. One example trail: an operation whose first attempt failed but that ended with an answer.
answered = {e["request_id"]: e for e in client_posts}
example = next((rid for rid in retried if rid in answered), None)
if example:
    print(f"\nTrail of request {example} (first attempt failed, then {answered[example]['status']}):")
    show_trail(example)
