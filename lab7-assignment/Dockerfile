# One image for both services and both consumers; compose.yaml picks the command.
ARG BASE=python:3.12-slim
FROM ${BASE}

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

# A normal user. /data is the only folder it can write to.
RUN useradd --system --uid 10001 app && mkdir /data && chown app /data

# Libraries first: this layer is rebuilt only when requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code last: a changed .py file rebuilds only from here.
COPY *.py exams30.csv ./

USER 10001
CMD ["uvicorn", "exam_scheduler_service:app", "--host", "0.0.0.0", "--port", "8001", "--no-access-log"]
