**Lab Assignment 3: The Exam Scheduler Service**
Name: Eman Majed Hedeeb
University ID: 120230612
Instructor: Dr Israa Ferwana
**Exam Scheduler Service**
http://127.0.0.1:8001/docs#/
**Campus Room Booking Service**
http://127.0.0.1:8000/docs#/

**The assignment** 
I created an Exam Scheduler Service using FastAPI. The service connects to the Room Booking Service to check available rooms and book a room for an exam.

**Delay Test**

I tested the Room Booking Service with different delay values using "BOOKING_DELAY".

When the delay increased, the response time also increased. This happened because the Exam Scheduler sends more than one request to the Room Booking Service.

The timeout controls how long the service waits for a response. If the timeout is too short, the request may fail before the other service responds.

# Experiment 1:
Milliseconds      : 844
Ticks             : 8444112
TotalDays         : 9.77327777777778E-06
TotalHours        : 0.000234558666666667
TotalMinutes      : 0.01407352
TotalSeconds      : 0.8444112
TotalMilliseconds : 844.4112


# Experiment 2:
Milliseconds      : 838
Ticks             : 18384970
TotalDays         : 2.1278900462963E-05
TotalHours        : 0.000510693611111111
TotalMinutes      : 0.0306416166666667
TotalSeconds      : 1.838497
TotalMilliseconds : 1838.497

# Experiment 3:
Milliseconds      : 185
Ticks             : 31858831
TotalDays         : 3.68736469907407E-05
TotalHours        : 0.000884967527777778
TotalMinutes      : 0.0530980516666667
TotalSeconds      : 3.1858831
TotalMilliseconds : 3185.8831
# retry test