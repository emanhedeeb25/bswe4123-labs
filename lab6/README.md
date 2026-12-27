
# Lab 6: Asynchronous Task Queues and Messaging

Name: Eman Majed Hedeeb
University ID: 120230612
Instructor: Dr Israa Ferwana

## Experiment 1: Two workers share one queue

**How many emails did each worker send? Was any event sent twice, or not at all?**

Worker A sent 10 emails and worker B sent 10. I checked the message ids and they were all different.

**What did the management page show in Ready and Unacked?**

With two workers: Ready = 8, Unacked = 2.
Unacked was 2 because there were two workers.


**Stop worker B and publish 20 more. What changes? What would you do if emails arrived too slowly?**

```
two workers: 22:36:58 -> 22:37:03   (A: 10, B: 10)
only A:      22:43:33 -> 22:43:43   (A: 20)
```

Answer: It took twice as long. If emails arrived too slowly, I would add more workers.

## Experiment 2: A worker stops in the middle

I used NOTIFY_DELAY=5.

```
23:42:01 B 66e1de7f... to 120200001
23:42:01 A 5f07a529... to 120200002
23:42:06 B b5916854... to 120200003
23:42:11 B caed25ba... to 120200004
23:42:16 B d3c27854... to 120200005
23:42:21 B dfab3243... to 120200006
23:42:26 B e4a5ab1b... to 120200007
23:42:31 B 4cb07ebb... to 120200008
23:42:36 B 4e06f43f... to 120200009
23:42:41 B d82e2cb9... to 120200010
```

**How many emails were sent? Was any event lost? Who sent the event A was working on?**
10  emails were sent , nothing lost of any event , b worker sent it 


**What did the broker do with that message, and which line made it possible?**
A stopped before ack , so it returned to the queue after sent, the line is ch.basic_ack
,basic_ack protected the message because it runs only after the email is sent.

## Experiment 3: The Enrollment Service publishes events

**Worker stopped: what did the students see, and where were the five events?**

Answer:The students saw OK 201, so the enrollment worked even though the worker was stopped. The five events were waiting in the queue.

**Broker stopped: what did the student see and what did the log say? Why is the email never sent? How does the outbox pattern fix it?**

```
client.log:     "request_id": "e0f056c468d5", "attempt": 1, "reason": "timeout"
client.log:     "request_id": "e0f056c468d5", "status": 201, "attempts": 2, "replayed": true
enrollment.log: "request_id": "4105b8d4f374", "message": "event NOT published", "error": "AMQPConnectionError"
```

Answer: The email will never be sent because RabbitMQ was stopped, so the event was not saved anywhere. The log said event NOT published.., With the outbox pattern, the service would save the event in its database together with the enrollment, and publish it later.
**Follow one enrollment (message_id)**

```
17:26:24.805 client     attempt failed   (timeout)
17:26:24.825 enrollment student enrolled (120200006, BSWE4123)
17:26:24.897 enrollment event published  message_id 85e15e73f1fe42cf9c433039350e1aa5
17:26:27.622 enrollment idempotent replay
17:26:27.627 client     201, attempts 2, replayed

outbox.log: 17:29:08 A 85e15e73f1fe42cf9c433039350e1aa5 to 120200006: enrolled in BSWE4123
```

## Experiment 4: Temporary failures and poison messages

```
17:50:12 [A] 18f8a7ff attempt 1 failed (mail server not answering); retry in 0.5 s
17:50:17 [A] 18f8a7ff attempt 2 failed (mail server not answering); retry in 1.0 s
17:50:21 [A] 18f8a7ff failed 3 times, moved to notifications.dead
```

**How long did it wait between attempts?**

Answer: It waited 0.5 s and then 1 s. After the third failed attempt, the message was moved to the dead-letter queue.

**How many emails were sent? What is in notifications.dead, and why?**

```
MAX_ATTEMPTS=3: 9 emails
  1. reason=rejected  attempts=1  b'{this is not JSON'
  2. reason=rejected  attempts=3  (event 18f8a7ff)

MAX_ATTEMPTS=1: 5 emails, 6 messages in notifications.dead (5 events + 1 poison)
```

Answer: 9 emails were sent. There were two messages in notifications.dead: one failed 3 times, and one was a broken message. Both had the reason rejected.The broken message was not valid JSON, so it could never be processed. It was rejected immediately without retries.

**What changes with MAX_ATTEMPTS=1? Which value would you choose for a real mail server, and why?**

Answer: With MAX_ATTEMPTS=1, more good messages went to the dead-letter queue and their emails were never sent. For a real mail server I would choose more attempts, because it may fail for a short time.

## Challenge 1: Idempotent worker

Before the fix (7 lines, 6 different ids):

```
17:59:04 A ace4d8a1... to 120200001
17:59:05 A a2edb5e9... to 120200002
17:59:05 A a080d533... to 120200003
17:59:22 A a080d533... to 120200003
17:59:22 A 5cd093d8... to 120200004
17:59:22 A a722404c... to 120200005
17:59:22 A 422df764... to 120200006
```

After the fix:

```
18:06:35 [A] duplicate 0d09e95d, already sent: ack and skip
18:06:35 [A] sent f112632a to 120200004 (BSWE4123)
18:06:35 [A] sent 01f2351c to 120200005 (BSWE3311)
18:06:35 [A] sent 68b0f9ad to 120200006 (BSWE4321)
```

**Explain the duplicate and the fix.**

Answer:The worker crashed after sending the email but before the ack, so RabbitMQ delivered the message again. I fixed it by saving the message_id and skipping repeated messages.

## Challenge 2: Publish-subscribe

```
A: 10 emails, B: 10 emails
[stats] total=20  {'BSWE4123': 7, 'BSWE3311': 7, 'BSWE4321': 6}
```

**Why do the notifiers share the events while stats receives all of them?**

Answer:The worker crashed after sending the email but before the ack, so RabbitMQ delivered the message again. I fixed it by saving the message_id and skipping repeated messages.