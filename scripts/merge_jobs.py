import json, math, statistics as st, sys
from pathlib import Path

d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
ARCH = {"x86": "x86_64", "arm": "aarch64"}
PARAMS = {"rounds": 20, "hash_n": 200000, "matrix_size": 120}

files = {a: [d / f"job-{m}-{i}.json" for i in range(1, 6)] for a, m in ARCH.items()}
missing = [f.name for fs in files.values() for f in fs if not f.is_file()]
if missing:
    sys.exit("LỖI: thiếu file: " + ", ".join(missing))

runs, unchecked = {}, set()
for arch, fs in files.items():
    runs[arch] = []
    for f in fs:
        try:
            r = json.loads(f.read_text())
            for k in ("machine", "rounds", "total_s", "rounds_per_s", "digest", "checksum"):
                r[k]
        except (ValueError, KeyError) as e:
            sys.exit(f"LỖI: {f.name} hỏng hoặc thiếu trường: {e}")
        for k in ("total_s", "rounds_per_s"):
            try:
                value = float(r[k])
            except (TypeError, ValueError):
                sys.exit(f"LỖI: {f.name}, {k} không phải số hợp lệ")
            if not math.isfinite(value) or value <= 0:
                sys.exit(f"LỖI: {f.name}, {k} phải lớn hơn 0")
            r[k] = value
        if r["machine"] != ARCH[arch]:
            sys.exit(f"LỖI: {f.name} có machine={r['machine']}, cần {ARCH[arch]}")
        for k, v in PARAMS.items():
            if k not in r:
                unchecked.add(k)
            elif r[k] != v:
                sys.exit(f"LỖI: {f.name} có {k}={r[k]}, cần {v}")
        runs[arch].append(r)

for key in ("digest", "checksum"):
    if len({json.dumps(r[key]) for rs in runs.values() for r in rs}) != 1:
        sys.exit(f"LỖI: {key} không khớp giữa các lượt/máy")

lines = ["# Tổng hợp Processing Job", "",
         "| Máy | Chỉ số | Mean | Độ lệch chuẩn mẫu | CV (%) |",
         "|---|---|---|---|---|"]
for arch, rs in runs.items():
    (d / f"job-{arch}.json").write_text(json.dumps(rs, indent=2))
    for k in ("total_s", "rounds_per_s"):
        values = [r[k] for r in rs]
        mean, sd = st.mean(values), st.stdev(values)
        cv = sd / mean * 100
        lines.append(f"| {arch} | {k} | {mean:.3f} | {sd:.3f} "
                     f"| {cv:.2f}{' (>5%, đo lại)' if cv > 5 else ''} |")
lines += ["", "digest và checksum: khớp."]
if unchecked:
    lines.append(f"Chưa xác minh được từ JSON (không có trường): {', '.join(sorted(unchecked))}.")

text = "\n".join(lines) + "\n"
(d / "job-summary.md").write_text(text)
print(text)
