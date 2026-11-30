import sys, time,httpx
exam_id,day = sys.argv[1],sys.argv[2]
body ={
    "id": exam_id,
    "course_code":"BSWE4123",
    "day" : day,
    "start_hour":9,
    "end_hour":11,"number_of_students":25
}
start =time.perf_counter()
r = httpx.post("http://127.0.0.1:8001/exams" ,json=body, timeout=120)
print(r.status_code,f"{time.perf_counter() - start:.2f} s")