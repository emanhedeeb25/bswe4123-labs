"""Lab 6 - shared RabbitMQ helpers: the exchange, a queue with its retry and
dead-letter queues, and publishing.
Every service that sends or receives events imports this file, so the names are written once.
"""
import json
import os
import uuid
from datetime import datetime, timezone

import pika

RABBIT_URL = os.getenv("RABBIT_URL", "amqp://guest:guest@localhost:5672/%2F")
EXCHANGE = "university"            
DEAD_EXCHANGE = "university.dead"  
QUEUES = {"exam.notifications": "exam.scheduled",
          "exam.timetable": "exam.scheduled"}
BACKOFF_MS = {1: 1000, 2: 2000}    


def connect() -> pika.BlockingConnection:
    params = pika.URLParameters(RABBIT_URL)
    params.socket_timeout = 2             
    params.connection_attempts = 1         
    return pika.BlockingConnection(params)


def declare(ch, queue: str, binding_key: str) -> None:
    """Create, if they do not exist yet, the exchanges, a durable queue bound to binding_key,
    its dead-letter queue '<queue>.dead' and its retry queues. Safe to call many times."""
    ch.exchange_declare(EXCHANGE, exchange_type="topic", durable=True)
    ch.exchange_declare(DEAD_EXCHANGE, exchange_type="direct", durable=True)
    ch.queue_declare(f"{queue}.dead", durable=True)
    ch.queue_bind(f"{queue}.dead", DEAD_EXCHANGE, routing_key=queue)
    ch.queue_declare(queue, durable=True, arguments={
        "x-dead-letter-exchange": DEAD_EXCHANGE,   
        "x-dead-letter-routing-key": queue,        
    })
    ch.queue_bind(queue, EXCHANGE, routing_key=binding_key)
    for attempt, ttl in BACKOFF_MS.items():
        ch.queue_declare(f"{queue}.retry{attempt}", durable=True, arguments={
            "x-message-ttl": ttl,               
            "x-dead-letter-exchange": "",       
            "x-dead-letter-routing-key": queue,
        })


def publish(routing_key: str, event: dict, message_id: str | None = None) -> str:
    """Publish one persistent event and wait for the broker to confirm it.
    Returns its message id. Opens a connection for each call: simple, but not the fastest."""
    message_id = message_id or uuid.uuid4().hex
    body = {"message_id": message_id, "type": routing_key,
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"), **event}
    with connect() as conn:
        ch = conn.channel()
        for queue, binding in QUEUES.items():
            declare(ch, queue, binding)
        ch.confirm_delivery()
        ch.basic_publish(exchange=EXCHANGE, routing_key=routing_key, body=json.dumps(body),
                         mandatory=True,
                         properties=pika.BasicProperties(delivery_mode=2, message_id=message_id,
                                                         content_type="application/json"))
    return message_id