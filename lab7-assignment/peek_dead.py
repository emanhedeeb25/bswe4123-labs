"""Show dead-letter messages without removing them.   python peek_dead.py [queue]"""
import sys

from messaging import connect

queue = sys.argv[1] if len(sys.argv) > 1 else "exam.notifications.dead"
with connect() as conn:
    ch = conn.channel()
    n = 0
    while True:
        method, props, body = ch.basic_get(queue)
        if method is None:
            break
        n += 1
        print(n, "attempts:", (props.headers or {}).get("x-attempt", 1), body[:200])
    print(n, "message(s) in", queue)

