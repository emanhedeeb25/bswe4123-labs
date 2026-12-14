# Lab 5: Building a Client for a Distributed Service
Name:Eman Majed Hedeeb
Univirsity ID: 120230612
Instructor:Dr. Israa Ferwana

# Phase 1 · In the lab session
**Part B · Idempotency keys in the Enrollment Service,Part C · The client**
1. Why does the service compare a fingerprint of the body, and not only the key?
2. Only successful results are saved under a key. What would go wrong if a 
3. In 503 were saved? lose_first_reply, the enrollment is saved before the delay. Why does that make it a lost reply and not a lost request?
4. Which operations does call retry? Why is a POST without a key never retried, unless you force it?
5. Why does the client keep the same X-Request-ID and the same Idempotency-Key on every attempt?
6. When no answer arrives, the client prints “the outcome is UNKNOWN”. Why not “failed”?
# Experiment 1 · The client, end to end

**For each command: the status code and the message the client printed.**

**Copy the trail of the first enrollment. How many log lines did one command produce, and in which services?**
**The second enroll sent a new key, but was still rejected. Why is this correct?**

# Experiment 2 · The lost reply
|How the client sent it|What the client printed|Was the student enrolled?|Was the client right?|
|No key, no retry|||||
|No key, forced retry|||||
|With a key(default)|||||
***************
**Follow the third operation with analyze_logs.py … --id. Copy its lines and explain each one.**
**In the second case nothing was enrolled twice, but the user saw an error. Give an example of an operation where the forced retry would do real harm.**
# Phase 2 · Follow-up activity 
# Experiment 3 · Time seen by the client and by the services
|Seen by|Request|p50 (ms)|p95 (ms)|
|client|POST /enrollments|||
|enrollment|POST /enrollments|||
|courses|GET /courses/{id}|||
****************
**Explain the difference between each row and the next one. What is the extra time spent on?**
**Which of the three numbers matters to the student who uses the system? Why should a team measure atthe client too?**
# Experiment 4 · A batch that is safe to run twice
**The summary line of steps 3 and 4. How many lines were ok, replayed and rejected in each run?**
**Look at how enroll-batch makes its keys. Why does a second run send the same keys? What would happen if it used uuid4() as enroll does?**
**When you pressed Ctrl+C, one line was probably in progress. What happened to it on the server, and how did the second run handle it?**
# Challenge · Make the keys robust