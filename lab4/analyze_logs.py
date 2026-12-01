"""Lab 4 - read JSON log files and summarise them.
Usage:
    python analyze_logs.py courses.log enrollment.log              # summary of all requests
    python analyze_logs.py courses.log enrollment.log --id 3f9a1c  # every line of one request
"""
import json
import re
import statistics
import sys
from collections import Counter, defaultdict

args = sys.argv[1:]
wanted_id = None
if "--id" in args:
    wanted_id = args[args.index("--id") + 1]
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

if wanted_id:  # follow one request across services
    for e in lines:
        if e.get("request_id", "").startswith(wanted_id):
            extra = {k: v for k, v in e.items() if k not in ("time", "level", "service", "request_id", "message")}
            print(f'{e["time"]}  {e["service"]:<10} {e["level"]:<7} {e["message"]:<28} {extra}')
    sys.exit()

requests = [e for e in lines if e["message"] == "request"]
print(f"{len(lines)} log lines, {len(requests)} requests\n")

print("Requests by service and status:")
for (service, status), n in sorted(Counter((e["service"], e["status"]) for e in requests).items()):
    print(f"  {service:<11} {status}  {n}")

print("\nResponse time by service and path (ms):")
times = defaultdict(list)
for e in requests:
    path = re.sub(r"/([A-Z]{4}\d{4}|\d+)(?=/|$)", "/{id}", e["path"])  # /courses/BSWE4321 -> /courses/{id}
    times[(e["service"], e["method"], path)].append(e["duration_ms"])
print(f'  {"service":<11} {"request":<34} {"count":>5} {"p50":>8} {"p95":>8}')
for (service, method, path), values in sorted(times.items()):
    p50 = statistics.median(values)
    p95 = statistics.quantiles(values, n=20)[18] if len(values) >= 2 else values[0]
    print(f"  {service:<11} {method + ' ' + path:<34} {len(values):>5} {p50:>8.1f} {p95:>8.1f}")

problems = Counter(e["message"] for e in lines if e["level"] in ("WARNING", "ERROR"))
if problems:
    print("\nWarnings and errors:")
    for message, n in problems.most_common():
        print(f"  {n:>4}  {message}")
