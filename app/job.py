
"""Processing Job: lặp nhiều vòng băm + nhân ma trận, in kết quả dạng JSON."""

import argparse
import json
import platform
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

from compute import hash_chain, matrix_checksum


def run_one_round(params: tuple[int, int]) -> tuple[str, str]:
    """Một vòng tất định; đặt ở top-level để ProcessPoolExecutor pickle được."""
    hash_n, matrix_size = params
    return hash_chain(hash_n), matrix_checksum(matrix_size)


def main():
    parser = argparse.ArgumentParser(
        description="Processing Job: băm SHA-256 và tính checksum ma trận."
    )

    # Số vòng lặp xử lý
    parser.add_argument(
        "--rounds",
        type=int,
        default=20,
        help="Số vòng thực hiện xử lý (1-100, mặc định: 20)"
    )

    # Số lần băm SHA-256
    parser.add_argument(
        "--hash-n",
        type=int,
        default=200_000,
        help="Số lần băm SHA-256 (1-2000000, mặc định: 200000)"
    )

    # Kích thước ma trận vuông
    parser.add_argument(
        "--matrix-size",
        type=int,
        default=120,
        help="Kích thước ma trận (1-300, mặc định: 120)"
    )

    # Đường dẫn lưu kết quả JSON
    parser.add_argument(
        "--out",
        help="Ghi kết quả ra file. Ví dụ: /tmp/result.json"
    )

    # Số worker chạy song song (1 = giữ nguyên cách chạy của K4a)
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Số worker song song (1-8, mặc định: 1)"
    )

    # Kiểu pool khi workers > 1
    parser.add_argument(
        "--executor",
        choices=("process", "thread"),
        default="process",
        help="process (mặc định) hoặc thread (đối chứng GIL); bỏ qua khi workers = 1"
    )

    args = parser.parse_args()

    # Kiểm tra giới hạn số vòng xử lý
    if not 1 <= args.rounds <= 100:
        parser.error("rounds phải nằm trong khoảng 1..100")

    # Kiểm tra giới hạn số lần băm
    if not 1 <= args.hash_n <= 2_000_000:
        parser.error("hash-n phải nằm trong khoảng 1..2000000")

    # Kiểm tra giới hạn kích thước ma trận
    if not 1 <= args.matrix_size <= 300:
        parser.error("matrix-size phải nằm trong khoảng 1..300")

    if not 1 <= args.workers <= 8:
        parser.error("workers phải nằm trong khoảng 1..8")

    # Bắt đầu đo thời gian xử lý (tính cả chi phí khởi tạo pool)
    start = time.perf_counter()

    # Lặp nhiều vòng băm SHA-256 và nhân ma trận
    if args.workers == 1:
        for _ in range(args.rounds):
            digest = hash_chain(args.hash_n)
            checksum = matrix_checksum(args.matrix_size)
    else:
        pool_cls = (ProcessPoolExecutor if args.executor == "process"
                    else ThreadPoolExecutor)
        params = [(args.hash_n, args.matrix_size)] * args.rounds
        with pool_cls(max_workers=args.workers) as pool:
            results = set(pool.map(run_one_round, params))
        if len(results) != 1:
            parser.exit(1, "LỖI: các vòng cho kết quả khác nhau\n")
        digest, checksum = results.pop()

    # Tổng thời gian thực hiện
    total = time.perf_counter() - start

    # Tạo kết quả JSON
    result = {
        "machine": platform.machine(),
        "rounds": args.rounds,
        "hash_n": args.hash_n,
        "matrix_size": args.matrix_size,
        "workers": args.workers,
        "executor": args.executor if args.workers > 1 else "none",
        "total_s": round(total, 3),
        "rounds_per_s": round(args.rounds / total, 3),
        "digest": digest,
        "checksum": checksum,
    }

    # Chuyển kết quả thành chuỗi JSON
    text = json.dumps(result)

    # In kết quả ra màn hình
    print(text)

    # Nếu có --out thì ghi kết quả vào file
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text + "\n")

        except OSError as exc:
            parser.exit(
                1,
                f"Không ghi được {args.out}: {exc}. "
                "Thử đường dẫn ghi được, ví dụ /tmp/result.json\n"
            )


if __name__ == "__main__":
    main()
