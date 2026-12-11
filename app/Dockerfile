# Image chính thức python:3.12-slim đã hỗ trợ cả linux/amd64 và linux/arm64
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY compute.py app.py job.py ./

EXPOSE 8080
# 2 worker = 2 vCPU của t3.small / t4g.small
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:8080", "app:app"]
