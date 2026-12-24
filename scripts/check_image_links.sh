#!/usr/bin/env bash
# V8. Chạy ở gốc repository. Mã thoát: 0 = ổn, 1 = đường dẫn ảnh sai, 2 = chạy sai thư mục.
[ -d docs ] && [ -d evidence ] || { echo "Hãy chạy ở gốc repository" >&2; exit 2; }
exec python3 - <<'PY'
import os, re, sys
from pathlib import Path
from urllib.parse import unquote

root = Path.cwd()
# Mọi file trong repo (so khớp đúng cả chữ hoa/thường, kể cả trên Windows)
files = set()
for d, dirs, names in os.walk(root):
    dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
    files.update((Path(d) / n).relative_to(root).as_posix() for n in names)

EXT = r"\.(?:png|jpe?g|gif|svg|webp)"
LINKS = [
    r"\]\(\s*<([^>]+)>",                               # ](<đường dẫn có dấu cách>)
    r"\]\(\s*([^<>()\s]+(?:\([^()\s]*\)[^()\s]*)*)",   # ](đường-dẫn "tiêu đề")
    r"^\s{0,3}\[[^\]]+\]:\s*<?([^>\s]+)",              # [ref]: đường-dẫn
    r"<img\b[^>]*?\ssrc\s*=\s*[\"']([^\"']+)",         # <img src="...">
]

def norm(base, target):
    return os.path.normpath(os.path.join(base, target)).replace(os.sep, "/")

bad = 0
for md in sorted(f for f in files if f.lower().endswith(".md")):
    base, fenced = os.path.dirname(md), False
    for no, line in enumerate((root / md).read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
            continue
        if fenced:
            continue
        found, rest = [], line
        for pat in LINKS:                               # link: tương đối từ file .md
            for m in re.finditer(pat, line, re.I):
                t = m.group(1)
                rest = rest.replace(t, " ")
                if re.match(r"[a-z][a-z0-9+.-]*:|//", t, re.I):
                    continue
                t = unquote(re.split(r"[?#]", t)[0])
                if re.search(EXT + "$", t, re.I):
                    ok = norm("", t.lstrip("/")) if t.startswith("/") else norm(base, t)
                    found.append((t, ok in files))
        # tên ảnh viết dạng chữ hoặc `code`, không phải link
        for t in re.findall(r"(?<![\w./:-])([\w./-]+" + EXT + r")(?![\w-])", re.sub(r"https?://\S+", " ", rest), re.I):
            if "/" in t:                                # chấp nhận tính từ file .md hoặc gốc repo
                ok = norm(base, t) in files or norm("", t.lstrip("/")) in files
            else:
                ok = any(os.path.basename(f) == t for f in files)
            found.append((t, ok))
        for t, ok in found:
            if not ok:
                bad += 1
                print(f"SAI: {md}:{no}: {t}")
                for f in sorted(files):
                    if os.path.basename(f) == os.path.basename(t):
                        print(f"     có thể là: {os.path.relpath(f, base or '.').replace(os.sep, '/')}")

print(f"{bad} đường dẫn sai" if bad else "Tất cả đường dẫn ảnh hợp lệ")
sys.exit(1 if bad else 0)
PY
