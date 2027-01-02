#!/usr/bin/env bash
# scripts/verify_s3.sh - Đồng bộ và xác nhận minh chứng trên S3 bằng aws s3 ls
set -euo pipefail

BUCKET="${BUCKET:-arm-vs-x86-hoang-189674884472}"
OUT_DIR="evidence/week4/s3"
mkdir -p "$OUT_DIR"

echo "=== 1. Đồng bộ tài liệu & minh chứng Tuần 1 lên prefix week1/ ==="
aws s3 sync evidence/week1/ "s3://${BUCKET}/week1/evidence/"
aws s3 cp docs/image/architecture.png "s3://${BUCKET}/week1/docs/image/architecture.png"
aws s3 cp docs/app-design.md "s3://${BUCKET}/week1/docs/app-design.md"
aws s3 cp docs/benchmark-plan.md "s3://${BUCKET}/week1/docs/benchmark-plan.md"
aws s3 cp docs/compatibility-plan.md "s3://${BUCKET}/week1/docs/compatibility-plan.md"
aws s3 cp docs/iam-config.md "s3://${BUCKET}/week1/docs/iam-config.md"
aws s3 cp docs/network-config.md "s3://${BUCKET}/week1/docs/network-config.md"
aws s3 cp docs/notes-container.md "s3://${BUCKET}/week1/docs/notes-container.md"
aws s3 cp docs/notes-infrastructure.md "s3://${BUCKET}/week1/docs/notes-infrastructure.md"
aws s3 cp infra/setup.sh "s3://${BUCKET}/week1/infra/setup.sh"
aws s3 cp report/bao-cao-tuan-1.md "s3://${BUCKET}/week1/report/bao-cao-tuan-1.md"

echo "=== 2. Đồng bộ minh chứng Tuần 2 lên prefix week2/ ==="
aws s3 sync evidence/week2/ "s3://${BUCKET}/week2/evidence/"
aws s3 cp docs/results-week2.md "s3://${BUCKET}/week2/docs/results-week2.md"
aws s3 cp report/bao-cao-tuan-2.md "s3://${BUCKET}/week2/report/bao-cao-tuan-2.md"

echo "=== 3. Đồng bộ kết quả & minh chứng Tuần 3 lên prefix week3/ ==="
aws s3 sync results/raw/ "s3://${BUCKET}/week3/results/raw/"
aws s3 sync results/retest/ "s3://${BUCKET}/week3/results/retest/"
aws s3 sync results/summary/ "s3://${BUCKET}/week3/results/summary/"
aws s3 sync results/summary-k1-retest/ "s3://${BUCKET}/week3/results/summary-k1-retest/"
aws s3 cp results/job-x86.json "s3://${BUCKET}/week3/results/job-x86.json"
aws s3 cp results/job-arm.json "s3://${BUCKET}/week3/results/job-arm.json"
aws s3 sync evidence/week3/ "s3://${BUCKET}/week3/evidence/"
aws s3 cp docs/benchmark-results.md "s3://${BUCKET}/week3/docs/benchmark-results.md"
aws s3 cp docs/pricing.md "s3://${BUCKET}/week3/docs/pricing.md"
aws s3 cp docs/Worklog.md "s3://${BUCKET}/week3/docs/Worklog.md"
aws s3 cp report/bao-cao-tuan-3.md "s3://${BUCKET}/week3/report/bao-cao-tuan-3.md"

echo "=== 4. Đồng bộ kết quả, tài liệu & báo cáo nghiệm thu Tuần 4 lên prefix week4/ ==="
aws s3 sync evidence/week4/ "s3://${BUCKET}/week4/evidence/" --delete
if [ -d "results/raw-k4-2vcpu" ]; then
  aws s3 sync results/raw-k4-2vcpu/ "s3://${BUCKET}/week4/results/raw-k4-2vcpu/"
fi
if [ -d "results/retest-w4" ]; then
  aws s3 sync results/retest-w4/ "s3://${BUCKET}/week4/results/retest-w4/"
fi
if [ -d "results/summary-k1-week4" ]; then
  aws s3 sync results/summary-k1-week4/ "s3://${BUCKET}/week4/results/summary-k1-week4/"
fi
aws s3 sync results/summary/ "s3://${BUCKET}/week4/results/summary/"
aws s3 sync docs/ "s3://${BUCKET}/week4/docs/"
if [ -f "report/bao-cao-tuan-4.md" ]; then
  aws s3 cp report/bao-cao-tuan-4.md "s3://${BUCKET}/week4/report/bao-cao-tuan-4.md"
fi
aws s3 cp README.md "s3://${BUCKET}/week4/README.md"

echo "=== 5. Xác nhận bằng aws s3 ls và lưu output vào repository ==="
aws s3 ls "s3://${BUCKET}/week1/" --recursive --human-readable --summarize | tee "${OUT_DIR}/s3-ls-week1.txt"
aws s3 ls "s3://${BUCKET}/week2/" --recursive --human-readable --summarize | tee "${OUT_DIR}/s3-ls-week2.txt"
aws s3 ls "s3://${BUCKET}/week3/" --recursive --human-readable --summarize | tee "${OUT_DIR}/s3-ls-week3.txt"
aws s3 ls "s3://${BUCKET}/week4/" --recursive --human-readable --summarize | tee "${OUT_DIR}/s3-ls-week4.txt"
aws s3 ls "s3://${BUCKET}/" --recursive --human-readable --summarize | tee "${OUT_DIR}/s3-ls-all-final.txt"
