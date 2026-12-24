#!/usr/bin/env python3
"""Tổng hợp kết quả benchmark K1/K2/K3 do benchmark/run.sh tạo ra.

Chạy từ thư mục gốc repository:
    python benchmark/summarize.py

Đầu vào:
    results/raw/K1-*/K1.csv
    results/raw/K2-*/K2.csv
    results/raw/K3-*/K3.csv

Đầu ra:
    results/summary/benchmark-summary.csv
    results/summary/benchmark-summary.md
"""

from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SCENARIOS = ("K1", "K2", "K3")
ARCHITECTURES = ("x86", "arm")
REQUIRED_COLUMNS = {
    "scenario", "arch", "run", "start_utc", "end_utc",
    "req_s", "mean_ms", "p50_ms", "p95_ms", "p99_ms",
    "requests", "success_requests", "http_errors", "socket_errors",
}
METRIC_COLUMNS = ("req_s", "mean_ms", "p50_ms", "p95_ms", "p99_ms")
COUNT_COLUMNS = ("requests", "success_requests", "http_errors", "socket_errors")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Tổng hợp CSV benchmark K1/K2/K3 thành CSV và Markdown."
    )
    root = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--raw-dir", type=Path, default=root / "results" / "raw",
        help="Thư mục chứa các thư mục K1-*, K2-*, K3-* (mặc định: results/raw).",
    )
    parser.add_argument(
        "--out-dir", type=Path, default=root / "results" / "summary",
        help="Thư mục ghi báo cáo (mặc định: results/summary).",
    )
    parser.add_argument(
        "--expected-runs", type=int, default=5,
        help="Số lượt kỳ vọng cho mỗi kịch bản/kiến trúc (mặc định: 5).",
    )
    parser.add_argument(
        "--cv-threshold", type=float, default=5.0,
        help="Ngưỡng CV phần trăm để cảnh báo đo lại (mặc định: 5).",
    )
    return parser.parse_args()


def number(row: dict[str, str], key: str, file: Path, line: int) -> float:
    raw = row.get(key, "")
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{file}:{line}: cột {key} không phải số: {raw!r}")
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{file}:{line}: cột {key} phải là số hữu hạn không âm")
    return value


def integer(row: dict[str, str], key: str, file: Path, line: int) -> int:
    value = number(row, key, file, line)
    if not value.is_integer():
        raise ValueError(f"{file}:{line}: cột {key} phải là số nguyên")
    return int(value)


def load_runs(raw_dir: Path) -> dict[tuple[str, str], list[dict[str, Any]]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    csv_files = sorted(
        path
        for scenario in SCENARIOS
        for path in raw_dir.glob(f"{scenario}-*/{scenario}.csv")
    )
    if not csv_files:
        raise ValueError(
            f"Chưa tìm thấy CSV benchmark trong {raw_dir}. "
            "Hãy chạy benchmark/run.sh K1, K2 hoặc K3 trước; "
            "không dùng các file Processing Job JSON thay cho CSV wrk."
        )

    seen: set[tuple[str, str, int, str]] = set()
    for file in csv_files:
        with file.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            columns = set(reader.fieldnames or [])
            missing = REQUIRED_COLUMNS - columns
            if missing:
                raise ValueError(
                    f"{file}: thiếu cột CSV: {', '.join(sorted(missing))}"
                )

            for line, row in enumerate(reader, start=2):
                scenario = row["scenario"].strip()
                arch = row["arch"].strip()
                if scenario not in SCENARIOS:
                    raise ValueError(f"{file}:{line}: scenario không hợp lệ: {scenario!r}")
                if scenario not in file.parts[-2]:
                    raise ValueError(
                        f"{file}:{line}: scenario trong dữ liệu {scenario} "
                        f"không khớp thư mục {file.parent.name}"
                    )
                if arch not in ARCHITECTURES:
                    raise ValueError(f"{file}:{line}: arch không hợp lệ: {arch!r}")

                run_no = integer(row, "run", file, line)
                if run_no < 1:
                    raise ValueError(f"{file}:{line}: run phải >= 1")
                start_utc = row["start_utc"].strip()
                end_utc = row["end_utc"].strip()
                if not start_utc or not end_utc:
                    raise ValueError(f"{file}:{line}: thiếu start_utc/end_utc")

                identity = (scenario, arch, run_no, start_utc)
                if identity in seen:
                    raise ValueError(
                        f"{file}:{line}: lượt đo bị trùng scenario/arch/run/start_utc"
                    )
                seen.add(identity)

                record: dict[str, Any] = {
                    "scenario": scenario,
                    "arch": arch,
                    "run": run_no,
                    "start_utc": start_utc,
                    "end_utc": end_utc,
                    "source": str(file),
                }
                for key in METRIC_COLUMNS:
                    record[key] = number(row, key, file, line)
                for key in COUNT_COLUMNS:
                    record[key] = integer(row, key, file, line)

                if record["req_s"] <= 0:
                    raise ValueError(f"{file}:{line}: req_s phải lớn hơn 0")
                if record["requests"] <= 0:
                    raise ValueError(f"{file}:{line}: requests phải lớn hơn 0")
                if record["success_requests"] + record["http_errors"] != record["requests"]:
                    raise ValueError(
                        f"{file}:{line}: success_requests + http_errors "
                        "phải bằng requests theo report.lua"
                    )
                grouped[(scenario, arch)].append(record)

    for records in grouped.values():
        records.sort(key=lambda item: (item["run"], item["start_utc"]))
    return grouped


def stats(values: list[float]) -> tuple[float, float | None, float | None]:
    mean = statistics.mean(values)
    if len(values) < 2:
        return mean, None, None
    sd = statistics.stdev(values)  # độ lệch chuẩn mẫu, đúng benchmark-plan.md
    cv = (sd / mean * 100) if mean else None
    return mean, sd, cv


def fmt(value: float | None, digits: int = 3) -> str:
    return "N/A" if value is None else f"{value:.{digits}f}"


def summarize(
    grouped: dict[tuple[str, str], list[dict[str, Any]]],
    expected_runs: int,
    cv_threshold: float,
) -> list[dict[str, Any]]:
    summaries: list[dict[str, Any]] = []
    for scenario in SCENARIOS:
        for arch in ARCHITECTURES:
            records = grouped.get((scenario, arch), [])
            if not records:
                continue
            item: dict[str, Any] = {
                "scenario": scenario,
                "arch": arch,
                "n": len(records),
                "expected_runs": expected_runs,
                "run_numbers": ";".join(str(r["run"]) for r in records),
                "total_requests": sum(r["requests"] for r in records),
                "total_success_requests": sum(r["success_requests"] for r in records),
                "total_http_errors": sum(r["http_errors"] for r in records),
                "total_socket_errors": sum(r["socket_errors"] for r in records),
            }
            denominator = item["total_requests"] + item["total_socket_errors"]
            item["error_rate_pct"] = (
                (item["total_http_errors"] + item["total_socket_errors"])
                / denominator * 100
                if denominator else 0.0
            )
            item["run_status"] = "ĐỦ LƯỢT" if len(records) >= expected_runs else "THIẾU LƯỢT"
            item["error_status"] = (
                "ĐẠT (<1%)" if item["error_rate_pct"] < 1.0 else "KHÔNG ĐẠT (>=1%)"
            )

            cv_warnings = []
            for metric in METRIC_COLUMNS:
                mean, sd, cv = stats([r[metric] for r in records])
                item[f"{metric}_mean"] = mean
                item[f"{metric}_sd_sample"] = sd
                item[f"{metric}_cv_pct"] = cv
                if cv is not None and cv > cv_threshold:
                    cv_warnings.append(metric)
            item["cv_status"] = (
                "ĐO LẠI: " + ", ".join(cv_warnings) if cv_warnings else "ĐẠT NGƯỠNG CV"
            )
            summaries.append(item)
    return summaries


def write_csv(path: Path, summaries: list[dict[str, Any]]) -> None:
    if not summaries:
        raise ValueError("Không có nhóm dữ liệu hợp lệ để ghi báo cáo.")
    fields = list(summaries[0].keys())
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(summaries)


def write_markdown(
    path: Path,
    summaries: list[dict[str, Any]],
    expected_runs: int,
    cv_threshold: float,
) -> None:
    by_key = {(item["scenario"], item["arch"]): item for item in summaries}
    lines = [
        "# Tổng hợp benchmark K1–K3",
        "",
        f"- Số lượt kỳ vọng: **{expected_runs} lượt/kiến trúc/kịch bản**.",
        "- Thống kê dùng trung bình và **độ lệch chuẩn mẫu** (n−1), theo `docs/benchmark-plan.md`.",
        f"- Ngưỡng cảnh báo: **CV > {cv_threshold:.2f}%**.",
        "- Throughput trong CSV là `success_requests/giây` theo `benchmark/report.lua`.",
        "",
        "## 1. Kết quả theo kịch bản và kiến trúc",
        "",
        "| Kịch bản | Máy | n | req/s Mean ± SD | CV req/s | p50 Mean (ms) | p95 Mean (ms) | p99 Mean (ms) | Error rate | Trạng thái |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for item in summaries:
        lines.append(
            f"| {item['scenario']} | {item['arch']} | {item['n']} "
            f"| {fmt(item['req_s_mean'])} ± {fmt(item['req_s_sd_sample'])} "
            f"| {fmt(item['req_s_cv_pct'], 2)}% "
            f"| {fmt(item['p50_ms_mean'])} | {fmt(item['p95_ms_mean'])} "
            f"| {fmt(item['p99_ms_mean'])} | {item['error_rate_pct']:.3f}% "
            f"| {item['run_status']}; {item['error_status']}; {item['cv_status']} |"
        )

    lines += ["", "## 2. So sánh throughput ARM/x86", ""]
    lines += [
        "| Kịch bản | ARM mean req/s | x86 mean req/s | Tỷ lệ ARM/x86 | Nhận xét |",
        "|---|---:|---:|---:|---|",
    ]
    for scenario in SCENARIOS:
        arm = by_key.get((scenario, "arm"))
        x86 = by_key.get((scenario, "x86"))
        if not arm or not x86:
            lines.append(f"| {scenario} | N/A | N/A | N/A | Chưa đủ dữ liệu hai kiến trúc |")
            continue
        ratio = arm["req_s_mean"] / x86["req_s_mean"] if x86["req_s_mean"] else None
        if ratio is None:
            comment = "Không tính được"
        elif ratio > 1:
            comment = f"ARM cao hơn {(ratio - 1) * 100:.2f}%"
        elif ratio < 1:
            comment = f"ARM thấp hơn {(1 - ratio) * 100:.2f}%"
        else:
            comment = "Tương đương"
        lines.append(
            f"| {scenario} | {arm['req_s_mean']:.3f} | {x86['req_s_mean']:.3f} "
            f"| {fmt(ratio, 4)} | {comment} |"
        )

    lines += [
        "",
        "## 3. Kiểm tra chất lượng dữ liệu",
        "",
        "- Mỗi lượt được đọc từ CSV do `benchmark/run.sh` tạo; script không tự tạo số liệu benchmark.",
        "- `N/A` ở SD/CV có nghĩa là nhóm chỉ có một lượt, chưa thể tính độ lệch chuẩn mẫu.",
        "- Nhóm có số lượt khác kỳ vọng, error rate >= 1% hoặc CV vượt ngưỡng cần được xem xét/đo lại.",
        "- Error rate được tính bằng `(HTTP errors + socket errors) / (requests + socket errors) × 100`.",
        "- Kết quả Processing Job JSON được tổng hợp riêng bởi `scripts/merge_jobs.py`, không trộn vào benchmark HTTP K1–K3.",
        "",
        "## 4. Chi tiết lượt đo",
        "",
    ]
    for scenario in SCENARIOS:
        for arch in ARCHITECTURES:
            item = by_key.get((scenario, arch))
            if item:
                lines.append(
                    f"- **{scenario}/{arch}:** {item['n']} lượt; run "
                    f"`{item['run_numbers']}`; {item['total_success_requests']} request thành công; "
                    f"{item['total_http_errors']} HTTP errors; "
                    f"{item['total_socket_errors']} socket errors."
                )
    lines += [
        "",
        "> Chưa dùng kết quả này để kết luận kiến trúc nào tốt hơn nếu số lượt chưa đủ, CV vượt ngưỡng, error rate không đạt điều kiện hoặc điều kiện đo giữa hai máy không tương đương.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    args = parse_args()
    if args.expected_runs < 2:
        print("LỖI: --expected-runs phải >= 2 để phù hợp quy trình benchmark.", file=sys.stderr)
        return 2
    if args.cv_threshold <= 0:
        print("LỖI: --cv-threshold phải lớn hơn 0.", file=sys.stderr)
        return 2

    try:
        grouped = load_runs(args.raw_dir)
        summaries = summarize(grouped, args.expected_runs, args.cv_threshold)
        args.out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = args.out_dir / "benchmark-summary.csv"
        md_path = args.out_dir / "benchmark-summary.md"
        write_csv(csv_path, summaries)
        write_markdown(md_path, summaries, args.expected_runs, args.cv_threshold)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 1

    print(f"Đã tổng hợp {sum(item['n'] for item in summaries)} lượt đo.")
    print(f"CSV:      {csv_path}")
    print(f"Markdown: {md_path}")
    print("Kiểm tra trạng thái số lượt, CV và error rate trước khi kết luận.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
