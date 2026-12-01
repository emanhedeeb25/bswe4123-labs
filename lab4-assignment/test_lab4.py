
import asyncio
import httpx

URL = "http://127.0.0.1:8001/exams"

async def send_request(client, number):
    data = {
        "id": f"BATCH{number}",
        "course_code": "CS101",
        "day": "2026-12-03",
        "start_hour": 10,
        "end_hour": 12,
        "number_of_students": 25
    }

    try:
        response = await client.post(URL, json=data)
        return response.status_code
    except httpx.RequestError:
        return "Connection Error"


async def main():
    async with httpx.AsyncClient(timeout=10) as client:
        tasks = [
            send_request(client, i)
            for i in range(1, 51)
        ]
        results = await asyncio.gather(*tasks)

    print("Total requests:", len(results))
    for code in sorted(set(results), key=str):
        print(f"Status {code}: {results.count(code)}")


asyncio.run(main())


