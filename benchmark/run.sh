set -euo pipefail

die() { echo "LỖI: $*" >&2; exit 1; }

SCEN=${1:?Cách dùng: run.sh K1|K2|K3}
: "${X86_IP:?Thiếu X86_IP (private IP máy t3.small)}"
: "${ARM_IP:?Thiếu ARM_IP (private IP máy t4g.small)}"
RUNS=${RUNS-5}
CONFIRM=${CONFIRM:-0}
DIR=$(cd "$(dirname "$0")" && pwd)
WRK=${WRK:-wrk}

[[ $RUNS =~ ^[1-9][0-9]*$ ]] || die "RUNS phải là số nguyên dương, nhận '$RUNS'"
[ "$RUNS" -ge 5 ] || echo "CẢNH BÁO: RUNS=$RUNS < 5, không dùng làm kết quả chính thức" >&2

case $SCEN in
  K1) CONN=20; URI=/health ;;
  K2) CONN=8;  URI='/hash?n=200000' ;;
  K3) CONN=8;  URI='/matrix?size=120' ;;
  *) die "Kịch bản không hợp lệ: $SCEN" ;;
esac

OUT="$DIR/../results/raw/$SCEN-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT"
CSV="$OUT/$SCEN.csv"

base() { if [ "$1" = x86 ]; then echo "http://$X86_IP:8080"; else echo "http://$ARM_IP:8080"; fi; }
get() { curl -fsS -m 30 "$(base "$1")$2" > "$3" || die "$1 không phản hồi $2"; echo >> "$3"; }
field() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$1" "$2" 2>/dev/null \
  || die "Không đọc được trường '$2' trong $1"; }

# 1. Đúng máy đúng kiến trúc
for a in x86 arm; do
  if [ $a = x86 ]; then want=x86_64; else want=aarch64; fi
  get $a /health "$OUT/health-$a.json"
  grep -qw "$want" "$OUT/health-$a.json" || die "$a: /health không trả $want (kiểm tra lại IP)"
done

# 2. Hai máy tính ra cùng kết quả
for a in x86 arm; do
  get $a '/hash?n=200000' "$OUT/hash-$a.json"
  get $a '/matrix?size=120' "$OUT/matrix-$a.json"
done
for pair in hash:digest matrix:checksum; do
  ep=${pair%:*}; key=${pair#*:}
  vx=$(field "$OUT/$ep-x86.json" $key); va=$(field "$OUT/$ep-arm.json" $key)
  [ "$vx" = "$va" ] || die "$key của /$ep khác nhau: x86=$vx arm=$va"
done

echo "scenario,arch,run,start_utc,end_utc,req_s,mean_ms,p50_ms,p95_ms,p99_ms,requests,success_requests,http_errors,socket_errors" > "$CSV"

for a in x86 arm; do
  echo "Warm-up $SCEN $a"
  "$WRK" -t2 -c$CONN -d30s "$(base $a)$URI" > "$OUT/warmup-$a.txt"
done

for i in $(seq 1 "$RUNS"); do
  for a in x86 arm; do
    if [ "$CONFIRM" = 1 ]; then
      read -rp "Kiểm tra CPUCreditBalance của $a, Enter để đo, Ctrl+C để dừng: "
    fi
    echo "$SCEN $a lượt $i/$RUNS"
    log="$OUT/$a-run$i.txt"
    start=$(date -u +%FT%TZ)
    "$WRK" -t2 -c$CONN -d60s --latency -s "$DIR/report.lua" "$(base $a)$URI" | tee "$log"
    end=$(date -u +%FT%TZ)
    line=$(grep '^CSV,' "$log") || die "Không có dòng CSV trong $log"
    echo "$SCEN,$a,$i,$start,$end,${line#CSV,}" >> "$CSV"
  done
done

# 3. Đủ số lượt, và chỉ ra lượt lỗi >= 1%
rows=$(($(wc -l < "$CSV") - 1))
[ "$rows" -eq $((RUNS * 2)) ] || die "Thiếu lượt: có $rows/$((RUNS * 2))"
awk -F, 'NR>1 { total=$11+$14; err=total ? ($13+$14)/total : 1
  if (err>=0.01) { printf "ĐO LẠI: %s lượt %s, error rate %.2f%%\n", $2, $3, err*100; bad=1 } }
  END { exit bad }' "$CSV" || die "Có lượt không hợp lệ, xem danh sách trên"

echo "Xong: $CSV. Đối chiếu start_utc/end_utc với CPUCreditBalance trên CloudWatch."
