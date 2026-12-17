# Image chính thức python:3.12-slim hỗ trợ cả linux/amd64 và linux/arm64
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY compute.py app.py job.py ./

USER nobody
EXPOSE 8080
# Chốt: 2 worker (= 2 vCPU), mỗi worker 1 thread vì tải thuần CPU
CMD ["gunicorn", "--workers", "2", "--threads", "1", "--bind", "0.0.0.0:8080", "app:app"]
