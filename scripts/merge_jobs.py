import argparse, json, math, statistics as st, sys
from pathlib import Path

ap = argparse.ArgumentParser(description="Tổng hợp Processing Job (K4a/K4b).")
ap.add_argument("dir", nargs="?", default=".", help="thư mục chứa job-<arch>-<i>.json")
ap.add_argument("--workers", type=int, default=1, help="số worker kỳ vọng (K4b: 2)")
ap.add_argument("--executor", choices=("process", "thread"), default="process")
ap.add_argument("--out-md", help="file Markdown tổng hợp (mặc định: <dir>/job-summary.md)")
args = ap.parse_args()
d = Path(args.dir)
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
        # JSON của K4a (tuần 3) không có trường workers, coi là 1 worker
        if r.get("workers", 1) != args.workers:
            sys.exit(f"LỖI: {f.name} có workers={r.get('workers', 1)}, cần {args.workers}")
        if args.workers > 1 and r.get("executor") != args.executor:
            sys.exit(f"LỖI: {f.name} có executor={r.get('executor')}, cần {args.executor}")
        for k, v in PARAMS.items():
            if k not in r:
                unchecked.add(k)
            elif r[k] != v:
                sys.exit(f"LỖI: {f.name} có {k}={r[k]}, cần {v}")
        runs[arch].append(r)

for key in ("digest", "checksum"):
    if len({json.dumps(r[key]) for rs in runs.values() for r in rs}) != 1:
        sys.exit(f"LỖI: {key} không khớp giữa các lượt/máy")

lines = [f"# Tổng hợp Processing Job ({args.workers} worker)", "",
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
out = Path(args.out_md) if args.out_md else d / "job-summary.md"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(text, encoding="utf-8")
print(text)
