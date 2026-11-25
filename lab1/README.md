Lab Assignment1:Is the service Up ,slow or Down?

Name:Eman Majed Hedeeb
University ID: 120230612
instructor:Dr.israaa Ferwana


step1: health endpoint 
port 8001/
(.venv) PS C:\Users\HP\bswe4123-labs\lab1-assignment> uvicorn service:app --port 8001
INFO:     Started server process [21612]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
INFO:     127.0.0.1:55640 - "GET /health HTTP/1.1" 200 OK
INFO:     127.0.0.1:58364 - "GET /health?delay=2 HTTP/1.1" 200 OK
......
{"status":"ok","uptime_seconds":56.70732355117798}
{"status":"ok","uptime_seconds":122.50266575813293}
port 8002/
(.venv) PS C:\Users\HP\bswe4123-labs\lab1-assignment> uvicorn service:app --port 8002
INFO:     Started server process [20828]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8002 (Press CTRL+C to quit)
INFO:     127.0.0.1:49668 - "GET /health HTTP/1.1" 200 OK
.....
{"status":"ok","uptime_seconds":92.96463012695312}
.....
INFO:     127.0.0.1:64889 - "GET /health?delay=2 HTTP/1.1" 200 OK
{"status":"ok","uptime_seconds":213.08208417892456}



port 8003/
(.venv) PS C:\Users\HP\bswe4123-labs\lab1-assignment> uvicorn service:app --port 8003
INFO:     Started server process [27896]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8003 (Press CTRL+C to quit)
INFO:     127.0.0.1:58573 - "GET /health HTTP/1.1" 200 OK
......
{"status":"ok","uptime_seconds":19.527653694152832}
......
INFO:     127.0.0.1:56941 - "GET /health?delay=2 HTTP/1.1" 200 OK
{"status":"ok","uptime_seconds":120.82286596298218}

..........
Step2:
(.venv) PS C:\Users\HP\bswe4123-labs\lab1-assignment> python monitor.py
10:27:00 8001: UP 72.4 ms  8002: UP 41.1 ms  8003: UP 38.5 ms
10:27:02 8001: UP 3.3 ms  8002: UP 3.3 ms  8003: UP 3.0 ms
10:27:04 8001: UP 3.0 ms  8002: UP 2.7 ms  8003: UP 2.5 ms
10:27:06 8001: UP 2.8 ms  8002: UP 2.9 ms  8003: UP 2.5 ms
10:27:08 8001: UP 2.9 ms  8002: UP 2.6 ms  8003: UP 2.8 ms
10:27:10 8001: UP 2.7 ms  8002: UP 2.2 ms  8003: UP 2.0 ms
10:27:12 8001: UP 2.9 ms  8002: UP 2.7 ms  8003: UP 2.7 ms
10:27:14 8001: UP 2.1 ms  8002: UP 1.7 ms  8003: UP 1.5 ms
10:27:16 8001: UP 2.6 ms  8002: UP 2.6 ms  8003: UP 2.8 ms
10:27:18 8001: UP 2.9 ms  8002: UP 2.9 ms  8003: UP 2.8 ms
10:27:20 8001: UP 3.2 ms  8002: UP 2.8 ms  8003: UP 2.9 ms
10:27:22 8001: UP 2.1 ms  8002: UP 2.1 ms  8003: UP 1.5 ms
10:27:24 8001: UP 3.2 ms  8002: UP 2.2 ms  8003: UP 2.2 ms
10:27:26 8001: UP 2.2 ms  8002: UP 2.3 ms  8003: UP 2.4 ms
10:27:28 8001: UP 3.0 ms  8002: UP 3.2 ms  8003: UP 3.3 ms
10:27:30 8001: UP 2.8 ms  8002: UP 2.5 ms  8003: UP 2.6 ms
10:27:32 8001: UP 2.1 ms  8002: UP 1.6 ms  8003: UP 1.7 ms
10:27:34 8001: UP 1.9 ms  8002: UP 1.6 ms  8003: UP 1.6 ms
10:27:36 8001: UP 1.9 ms  8002: UP 1.5 ms  8003: UP 1.5 ms
10:27:38 8001: UP 2.2 ms  8002: UP 1.9 ms  8003: UP 1.7 ms
10:27:40 8001: UP 2.8 ms  8002: UP 2.5 ms  8003: UP 2.8 ms
10:27:42 8001: UP 2.8 ms  8002: UP 2.5 ms  8003: UP 2.1 ms
10:27:44 8001: UP 3.8 ms  8002: UP 3.4 ms  8003: UP 3.0 ms
10:27:46 8001: UP 3.6 ms  8002: UP 3.0 ms  8003: UP 2.6 ms
10:27:48 8001: UP 2.8 ms  8002: UP 2.4 ms  8003: UP 2.4 ms
10:27:50 8001: UP 2.6 ms  8002: UP 2.2 ms  8003: UP 2.2 ms
10:27:52 8001: UP 2.0 ms  8002: UP 1.5 ms  8003: UP 2.1 ms
10:27:54 8001: UP 2.7 ms  8002: UP 2.6 ms  8003: UP 2.4 ms
10:27:56 8001: UP 2.0 ms  8002: UP 2.8 ms  8003: UP 2.0 ms
10:27:58 8001: UP 3.0 ms  8002: UP 2.6 ms  8003: UP 2.6 ms
10:28:00 8001: UP 3.1 ms  8002: UP 3.6 ms  8003: UP 3.4 ms
10:28:02 8001: UP 3.0 ms  8002: UP 2.9 ms  8003: UP 2.2 ms
10:28:04 8001: UP 3.5 ms  8002: UP 3.8 ms  8003: UP 2.9 ms
10:28:06 8001: UP 3.6 ms  8002: UP 2.6 ms  8003: UP 2.7 ms
10:28:08 8001: UP 2.2 ms  8002: UP 2.0 ms  8003: UP 1.9 ms
10:28:10 8001: UP 2.8 ms  8002: UP 2.7 ms  8003: UP 2.8 ms
10:28:12 8001: UP 2.7 ms  8002: UP 2.8 ms  8003: UP 2.9 ms
10:28:14 8001: UP 2.0 ms  8002: UP 1.8 ms  8003: UP 1.6 ms
10:28:16 8001: UP 2.6 ms  8002: UP 2.7 ms  8003: UP 2.7 ms
10:28:18 8001: UP 2.6 ms  8002: UP 2.4 ms  8003: UP 2.3 ms
10:28:20 8001: UP 3.0 ms  8002: UP 2.6 ms  8003: UP 2.6 ms
10:28:22 8001: UP 3.7 ms  8002: UP 3.0 ms  8003: UP 2.7 ms
10:28:24 8001: UP 2.1 ms  8002: UP 1.7 ms  8003: UP 1.5 ms
10:28:26 8001: UP 2.8 ms  8002: UP 2.9 ms  8003: UP 2.9 ms
10:28:28 8001: UP 2.1 ms  8002: UP 1.8 ms  8003: UP 1.8 ms
10:28:30 8001: UP 2.7 ms  8002: UP 2.6 ms  8003: UP 2.6 ms
10:28:32 8001: UP 3.6 ms  8002: UP 3.4 ms  8003: UP 3.1 ms
10:28:34 8001: UP 3.7 ms  8002: UP 3.2 ms  8003: UP 2.7 ms
10:28:36 8001: UP 3.5 ms  8002: UP 3.0 ms  8003: UP 3.2 ms
10:28:38 8001: UP 2.8 ms  8002: UP 2.5 ms  8003: UP 2.2 ms
10:28:40 8001: UP 2.5 ms  8002: UP 2.1 ms  8003: UP 1.9 ms
10:28:42 8001: UP 3.0 ms  8002: UP 2.3 ms  8003: UP 1.7 ms
10:28:44 8001: UP 3.3 ms  8002: UP 2.5 ms  8003: UP 2.5 ms
10:28:46 8001: UP 7.2 ms  8002: UP 3.6 ms  8003: UP 3.9 ms
10:28:48 8001: UP 2.9 ms  8002: UP 2.8 ms  8003: UP 2.8 ms
10:28:50 8001: UP 2.3 ms  8002: UP 2.0 ms  8003: UP 2.1 ms
10:28:52 8001: UP 2.9 ms  8002: UP 2.5 ms  8003: UP 3.3 ms
10:28:54 8001: UP 2.6 ms  8002: UP 2.2 ms  8003: UP 2.3 ms
10:28:56 8001: UP 2.4 ms  8002: UP 1.9 ms  8003: UP 1.9 ms
10:28:58 8001: UP 2.2 ms  8002: UP 1.8 ms  8003: UP 1.9 ms
10:29:00 8001: UP 2.8 ms  8002: UP 2.5 ms  8003: UP 2.1 ms
10:29:02 8001: UP 3.1 ms  8002: UP 2.7 ms  8003: UP 2.8 ms
10:29:04 8001: UP 2.6 ms  8002: UP 2.3 ms  8003: UP 2.2 ms
10:29:06 8001: UP 2.5 ms  8002: UP 2.5 ms  8003: UP 2.5 ms
10:29:08 8001: UP 3.0 ms  8002: UP 2.9 ms  8003: UP 2.7 ms
10:29:10 8001: UP 3.2 ms  8002: UP 3.1 ms  8003: UP 3.1 ms
10:29:12 8001: UP 3.0 ms  8002: UP 2.7 ms  8003: UP 2.8 ms
10:29:14 8001: UP 2.6 ms  8002: UP 2.6 ms  8003: UP 2.4 ms
10:29:16 8001: UP 2.5 ms  8002: UP 2.3 ms  8003: UP 2.2 ms
10:29:18 8001: UP 2.5 ms  8002: UP 2.3 ms  8003: UP 2.2 ms
10:29:21 8001: UP 3.0 ms  8002: UP 2.8 ms  8003: UP 2.7 ms
10:29:23 8001: UP 2.7 ms  8002: UP 2.4 ms  8003: UP 2.7 ms
10:29:25 8001: UP 2.7 ms  8002: UP 2.1 ms  8003: UP 2.0 ms
10:29:27 8001: UP 2.1 ms  8002: UP 2.0 ms  8003: UP 1.9 ms
10:29:29 8001: UP 2.9 ms  8002: UP 2.4 ms  8003: UP 2.3 ms
10:29:31 8001: UP 2.6 ms  8002: UP 3.4 ms  8003: UP 2.9 ms
10:29:33 8001: UP 2.8 ms  8002: UP 2.3 ms  8003: UP 2.4 ms
10:29:35 8001: UP 2.7 ms  8002: UP 2.5 ms  8003: UP 2.8 ms
10:29:37 8001: UP 3.1 ms  8002: UP 2.9 ms  8003: UP 2.7 ms
10:29:39 8001: UP 2.8 ms  8002: UP 2.6 ms  8003: UP 2.7 ms
10:29:41 8001: UP 2.8 ms  8002: UP 2.7 ms  8003: UP 2.8 ms
10:29:43 8001: UP 2.3 ms  8002: UP 2.1 ms  8003: UP 2.1 ms
10:29:45 8001: UP 1.9 ms  8002: UP 1.6 ms  8003: UP 1.6 ms
10:29:47 8001: UP 2.6 ms  8002: UP 2.0 ms  8003: UP 1.9 ms
10:29:49 8001: UP 3.8 ms  8002: UP 2.8 ms  8003: UP 2.2 ms
10:29:51 8001: UP 3.4 ms  8002: UP 2.9 ms  8003: UP 3.0 ms
10:29:53 8001: UP 4.0 ms  8002: UP 3.8 ms  8003: UP 3.6 ms
10:29:55 8001: UP 3.9 ms  8002: UP 3.7 ms  8003: UP 2.9 ms
10:29:57 8001: UP 2.6 ms  8002: UP 2.3 ms  8003: UP 2.5 ms
10:30:00 8001: UP 2.6 ms  8002: DOWN  8003: UP 2.3 ms
10:30:03 8001: UP 2.7 ms  8002: DOWN  8003: UP 2.9 ms
10:30:06 8001: UP 2.9 ms  8002: DOWN  8003: UP 4.1 ms
10:30:09 8001: UP 2.0 ms  8002: DOWN  8003: UP 2.4 ms
10:30:12 8001: UP 3.7 ms  8002: DOWN  8003: UP 3.7 ms
10:30:15 8001: UP 2.6 ms  8002: DOWN  8003: UP 4.0 ms
10:30:18 8001: UP 4.8 ms  8002: DOWN  8003: UP 1.7 ms
10:30:21 8001: UP 2.1 ms  8002: DOWN  8003: UP 2.6 ms
10:30:24 8001: UP 2.8 ms  8002: DOWN  8003: UP 2.1 ms
10:30:27 8001: UP 2.6 ms  8002: DOWN  8003: UP 3.2 ms
10:30:30 8001: UP 3.2 ms  8002: DOWN  8003: UP 2.2 ms
10:30:32 8001: UP 3.0 ms  8002: UP 50.8 ms  8003: UP 3.7 ms
10:30:34 8001: UP 3.2 ms  8002: UP 3.4 ms  8003: UP 3.9 ms
10:30:36 8001: UP 1.8 ms  8002: UP 1.6 ms  8003: UP 1.8 ms
10:30:38 8001: UP 2.5 ms  8002: UP 2.2 ms  8003: UP 2.4 ms
10:30:40 8001: UP 2.7 ms  8002: UP 2.1 ms  8003: UP 2.4 ms
10:30:42 8001: UP 3.4 ms  8002: UP 3.1 ms  8003: UP 3.2 ms
10:30:44 8001: UP 2.4 ms  8002: UP 2.2 ms  8003: UP 2.8 ms
10:30:46 8001: UP 1.7 ms  8002: UP 1.5 ms  8003: UP 1.4 ms

...........
Step3:
(.venv) PS C:\Users\HP\bswe4123-labs\lab1-assignment> python monitor.py
10:32:15 8001: UP 5.9 ms  8002: SLOW 803.7 ms  8003: UP 14.3 ms
10:32:18 8001: UP 3.0 ms  8002: SLOW 813.7 ms  8003: UP 2.1 ms
10:32:20 8001: UP 3.0 ms  8002: SLOW 803.0 ms  8003: UP 2.2 ms
10:32:23 8001: UP 2.9 ms  8002: SLOW 804.8 ms  8003: UP 2.9 ms
10:32:26 8001: UP 2.8 ms  8002: SLOW 803.2 ms  8003: UP 2.8 ms
10:32:29 8001: UP 3.2 ms  8002: SLOW 803.4 ms  8003: UP 2.7 ms
10:32:32 8001: UP 2.8 ms  8002: SLOW 803.3 ms  8003: UP 2.8 ms
10:32:35 8001: UP 3.0 ms  8002: SLOW 803.5 ms  8003: UP 2.9 ms
10:32:37 8001: UP 2.7 ms  8002: SLOW 803.5 ms  8003: UP 2.7 ms
10:32:40 8001: UP 3.7 ms  8002: SLOW 802.7 ms  8003: UP 1.9 ms
10:32:43 8001: UP 2.7 ms  8002: SLOW 803.2 ms  8003: UP 3.2 ms
10:32:46 8001: UP 3.5 ms  8002: SLOW 803.9 ms  8003: UP 2.1 ms
10:32:49 8001: UP 3.2 ms  8002: SLOW 803.2 ms  8003: UP 2.7 ms
10:32:51 8001: UP 3.6 ms  8002: SLOW 803.1 ms  8003: UP 2.7 ms
10:32:54 8001: UP 2.9 ms  8002: SLOW 803.1 ms  8003: UP 2.8 ms
10:32:57 8001: UP 2.4 ms  8002: SLOW 804.0 ms  8003: UP 2.6 ms
.......
Step4:
(.venv) PS C:\Users\HP\bswe4123-labs\lab1-assignment> python monitor.py
11:48:07 8001: UP 21.6 ms  8002: SLOW 846.5 ms  8003: UP 57.9 ms
11:48:10 8001: UP 3.1 ms  8002: SLOW 824.3 ms  8003: UP 10.5 ms
11:48:13 8001: UP 4.6 ms  8002: SLOW 804.8 ms  8003: UP 3.4 ms
11:48:15 8001: UP 4.3 ms  8002: SLOW 804.6 ms  8003: UP 4.1 ms
11:48:18 8001: UP 4.4 ms  8002: SLOW 805.1 ms  8003: UP 4.2 ms
11:48:21 8001: UP 4.8 ms  8002: SLOW 805.1 ms  8003: UP 3.3 ms
11:48:24 8001: UP 3.6 ms  8002: SLOW 803.7 ms  8003: UP 3.3 ms
11:48:27 8001: UP 2.9 ms  8002: SLOW 803.3 ms  8003: UP 2.7 ms
11:48:30 8001: UP 3.6 ms  8002: SLOW 805.0 ms  8003: UP 4.2 ms
11:48:32 8001: UP 3.3 ms  8002: SLOW 804.1 ms  8003: UP 3.3 ms
11:48:35 8001: UP 4.2 ms  8002: SLOW 804.7 ms  8003: UP 3.7 ms
11:48:39 8001: UP 4.7 ms  8002: SLOW 818.0 ms  8003: CHECKING (1/3)
11:48:43 8001: UP 4.5 ms  8002: SLOW 805.0 ms  8003: CHECKING (2/3)
11:48:47 8001: UP 4.0 ms  8002: SLOW 805.9 ms  8003: DOWN
11:48:50 8001: UP 3.6 ms  8002: SLOW 805.3 ms  8003: DOWN
11:48:54 8001: UP 10.3 ms  8002: SLOW 806.3 ms  8003: DOWN
11:48:58 8001: UP 3.5 ms  8002: SLOW 803.8 ms  8003: DOWN
11:49:01 8001: UP 3.5 ms  8002: SLOW 804.2 ms  8003: UP 54.4 ms
11:49:04 8001: UP 5.0 ms  8002: SLOW 805.3 ms  8003: UP 4.0 ms
11:49:07 8001: UP 4.5 ms  8002: SLOW 805.0 ms  8003: UP 3.9 ms
11:49:09 8001: UP 3.7 ms  8002: SLOW 803.9 ms  8003: UP 3.3 ms
11:49:12 8001: UP 4.6 ms  8002: SLOW 803.6 ms  8003: UP 4.4 ms
11:49:15 8001: UP 3.6 ms  8002: SLOW 803.9 ms  8003: UP 3.9 ms
11:49:18 8001: UP 3.9 ms  8002: SLOW 805.5 ms  8003: UP 4.7 ms
11:49:21 8001: UP 4.1 ms  8002: SLOW 804.7 ms  8003: UP 3.5 ms
11:49:24 8001: UP 4.4 ms  8002: SLOW 803.8 ms  8003: UP 3.1 ms
11:49:26 8001: UP 3.7 ms  8002: SLOW 851.4 ms  8003: UP 2.6 ms