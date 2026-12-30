# One image for both services and both consumers; compose.yaml picks the command.
ARG BASE=python:3.13-slim
FROM ${BASE}

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app


RUN useradd --system --uid 10001 app && mkdir /data && chown app /data


COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY *.py exams30.csv ./

USER 10001
CMD ["uvicorn", "exam_scheduler_service:app", "--host", "0.0.0.0", "--port", "8001", "--no-access-log"]
