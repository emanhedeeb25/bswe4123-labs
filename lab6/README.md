# Lab 6: Asynchronous Task Queues and Messaging

Name: Eman Majed Hedeeb  
University ID: 120230612  
Instructor: Dr Israa Ferwana
# Experiment 1 · Two workers share one queue
**Record and answer**
1. How many emails did each worker send? Was any event sent twice, or not at all? 
Worker A sent 10 emails and worker B sent 10. I checked the message ids and they were all different.
2. While the events were processed, what did the management page show in the Ready and Unacked
columns of notification?
3. Stop worker B and publish 20 more. What changes? What would you do if the emails arrived too
slowly?

While processing, Ready was puplish event and Unacked was sent , because took time.
After stopping B, ___. It took ___. If emails were too slow, I would ___ because ___.

# Experiment 2 · A worker stops in the middle
**Record and answer**
1. How many emails were sent in all? Was any event lost? Which worker sent the event that A was
working on when you stopped it?
2. Explain what the broker did with that message, and which line of 
notifier.py made it possible.

(.venv) PS C:\Users\HP\bswe4123-labs\lab6> Get-Content outbox.log
23:42:01 B 66e1de7f61694c47a48118927a653282 to 120200001: enrolled in BSWE4123
23:42:01 A 5f07a52929e84e9ca75a46e81f9230ee to 120200002: enrolled in BSWE3311
23:42:06 B b59168541bde421492933468f376cb16 to 120200003: enrolled in BSWE4321
23:42:11 B caed25bad2da4a09889ad05bd7d8d3c4 to 120200004: enrolled in BSWE4123
23:42:16 B d3c278543b66427ba77b4546e8e8dcfa to 120200005: enrolled in BSWE3311
23:42:21 B dfab32430f8f43f295b131e92f07fcba to 120200006: enrolled in BSWE4321
23:42:26 B e4a5ab1bcc88402dbb7a8b58c6a69ba7 to 120200007: enrolled in BSWE4123
23:42:31 B 4cb07ebb359c47e193b5523a5766bb71 to 120200008: enrolled in BSWE3311
23:42:36 B 4e06f43f1f714ce3b2c5589e3b73346a to 120200009: enrolled in BSWE4321
23:42:41 B d82e2cb956b6402d8b03ea617b93c963 to 120200010: enrolled in BSWE4123