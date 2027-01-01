#!/usr/bin/env bash
# V4.3: chạy trên TỪNG máy bench-x86 và bench-arm (đã docker login ECR).
set -euo pipefail
IMG=189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v2
ARCH=$(uname -m)
OUT=${OUT:-k4b-$ARCH}
mkdir -p "$OUT"
job() { docker run --rm "$IMG" python job.py --rounds 20 --hash-n 200000 --matrix-size 120 "$@"; }

docker pull "$IMG"
for i in 0 1 2 3 4 5; do          # lượt 0 là warm-up
  job --workers 2 --executor process | tee "$OUT/job-$ARCH-$i.json"
done

# Phép thử GIL (không tính vào bảng chính)
job --workers 2 --executor thread | tee "$OUT/gil-thread-$ARCH.json"

# Minh chứng CPU: chạy một job dài rồi chụp docker stats
docker run -d --name k4b-stats "$IMG" python job.py --rounds 100 --workers 2 >/dev/null
sleep 5
docker stats --no-stream k4b-stats | tee "$OUT/docker-stats-$ARCH.txt"
docker rm -f k4b-stats >/dev/null
echo "Xong. Chép thư mục $OUT về máy."
