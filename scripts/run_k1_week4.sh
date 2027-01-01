#!/usr/bin/env bash
# V4.4: K1 kiểm soát chặt, chạy trên bench-loadgen từ gốc repository.
# Cần X86_IP, ARM_IP; container trên hai máy đích đang chạy (dùng image v1 để so được với đợt trước).
set -euo pipefail
: "${X86_IP:?Thiếu X86_IP}" "${ARM_IP:?Thiếu ARM_IP}"
OUT=results/retest-w4/K1-$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$OUT"
CSV=$OUT/K1.csv
url() { if [ "$1" = x86 ]; then echo "http://$X86_IP:8080/health"; else echo "http://$ARM_IP:8080/health"; fi; }

for a in x86 arm; do curl -fsS -m 10 "$(url $a)" | tee "$OUT/health-$a.json"; echo; done
echo "scenario,arch,run,start_utc,end_utc,req_s,mean_ms,p50_ms,p95_ms,p99_ms,requests,success_requests,http_errors,socket_errors" > "$CSV"

# Warm-up một lần cho mỗi kiến trúc
for a in x86 arm; do
  echo "Warm-up K1: $a"
  wrk -t2 -c20 -d60s "$(url "$a")" > "$OUT/$a-warmup.txt"
done

# Nghỉ 60 giây trước khi đo chính thức
sleep 60

for i in 1 2 3 4 5; do
  if [ $((i % 2)) = 1 ]; then order="x86 arm"; else order="arm x86"; fi
  for a in $order; do
    echo "K1 $a lượt $i/5: đo 60s"
    start=$(date -u +%FT%TZ)
    wrk -t2 -c20 -d60s --latency -s benchmark/report.lua "$(url $a)" | tee "$OUT/$a-run$i.txt"
    end=$(date -u +%FT%TZ)
    line=$(grep '^CSV,' "$OUT/$a-run$i.txt")
    echo "K1,$a,$i,$start,$end,${line#CSV,}" >> "$CSV"
  done
done

python3 benchmark/summarize.py --raw-dir results/retest-w4 --out-dir results/summary-k1-week4
echo "Xem CV trong results/summary-k1-week4/benchmark-summary.md (chỉ giữ một đợt trong results/retest-w4)."
