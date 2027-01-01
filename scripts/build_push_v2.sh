#!/usr/bin/env bash
# V4.2: build & push image multi-arch :v2 (không đụng :v1). Chạy ở gốc repository.
set -euo pipefail
REGISTRY=189674884472.dkr.ecr.us-east-1.amazonaws.com
IMG_V2=$REGISTRY/arm-vs-x86-app:v2
OUT=evidence/week4/manifest/ecr-manifest-v2-inspect.txt

aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin "$REGISTRY"
docker buildx build --platform linux/amd64,linux/arm64 -t "$IMG_V2" --push app/
mkdir -p "$(dirname "$OUT")"
docker buildx imagetools inspect "$IMG_V2" | tee "$OUT"
grep -q 'linux/amd64' "$OUT" && grep -q 'linux/arm64' "$OUT" || { echo "LỖI: manifest thiếu nền tảng" >&2; exit 1; }
