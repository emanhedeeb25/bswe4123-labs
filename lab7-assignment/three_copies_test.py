import httpx, collections
U="http://room-booking:8000"
body=lambda p:{"room_id":"B205","date":"2027-07-01","start_hour":9,"end_hour":11,"purpose":p}
first=httpx.put(f"{U}/bookings/EX7001", json=body("first")); print("PUT EX7001", first.status_code)
print("30 x GET EX7001:", dict(collections.Counter(httpx.get(f"{U}/bookings/EX7001").status_code for _ in range(30))))
c=collections.Counter(httpx.put(f"{U}/bookings/EX{7100+i}", json=body(f"clash{i}")).status_code for i in range(10))
print("10 other exams, same room and time:", dict(c))
