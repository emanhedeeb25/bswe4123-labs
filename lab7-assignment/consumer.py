"""The reliability rules, written once for both consumers."""
import json
import os
import signal
import time

import pika

from messaging import BACKOFF_MS, QUEUES, connect, declare
from observability import get_logger

MAX_ATTEMPTS = 3
MAX_WAIT_S = 30       # the longest pause between two connection attempts
REQUIRED = {"message_id": str, "exam_id": str, "course_code": str, "day": str,
            "start_hour": int, "end_hour": int, "room_id": str}


class TemporaryError(Exception):
    """Trying again later may work."""


def parse(body: bytes) -> dict:
    """Return the event, or raise ValueError if it is malformed."""
    event = json.loads(body)
    if not isinstance(event, dict):
        raise ValueError("not a JSON object")
    for name, kind in REQUIRED.items():
        if not isinstance(event.get(name), kind):
            raise ValueError(f"missing or wrong field: {name}")
    return event


def run(queue: str, worker: str, work) -> None:
    """work(event, log) does the job. It returns False if the event was handled before."""
    log = get_logger(worker)

    def say(level, message, **fields):
        log.log(level, message, extra={"fields": fields})

    def handle(ch, method, props, body):
        attempt = (props.headers or {}).get("x-attempt", 1)
        try:
            event = parse(body)
        except ValueError as error:
            say(40, "malformed, to dead-letter queue", reason=str(error))
            ch.basic_nack(method.delivery_tag, requeue=False)
            return
        ids = {"message_id": event["message_id"], "exam_id": event["exam_id"], "attempt": attempt}
        if method.redelivered:
            say(30, "redelivered", **ids)
        try:
            done = work(event, say)
        except Exception as error:      
            if attempt >= MAX_ATTEMPTS:
                say(40, "gave up, to dead-letter queue", reason=str(error), **ids)
                ch.basic_nack(method.delivery_tag, requeue=False)
                return
            say(30, "failed, will retry", reason=str(error),
                wait_s=BACKOFF_MS[attempt] / 1000, **ids)
            # confirmed copy into the retry queue FIRST, then ack the original
            ch.basic_publish("", f"{queue}.retry{attempt}", body, mandatory=True,
                             properties=pika.BasicProperties(
                                 delivery_mode=2, message_id=props.message_id,
                                 headers={"x-attempt": attempt + 1}))
            ch.basic_ack(method.delivery_tag)
            return
        say(20, "handled" if done else "duplicate skipped", **ids)
        ch.basic_ack(method.delivery_tag)       

    def stop(signum, frame):        # "docker compose stop" sends SIGTERM
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    wait = 1
    try:
        while True:                 # connect; if the broker goes away, wait and try again
            try:
                with connect() as conn:
                    ch = conn.channel()
                    declare(ch, queue, QUEUES[queue])
                    ch.confirm_delivery()
                    ch.basic_qos(prefetch_count=1)
                    ch.basic_consume(queue, handle)
                    say(20, "waiting", queue=queue, pid=os.getpid())
                    wait = 1
                    ch.start_consuming()
            except (pika.exceptions.AMQPError, OSError) as error:
                say(30, "no broker, will reconnect", reason=type(error).__name__, wait_s=wait)
                time.sleep(wait)
                wait = min(wait * 2, MAX_WAIT_S)
    except KeyboardInterrupt:
        say(20, "stopped")
