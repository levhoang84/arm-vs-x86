
"""Processing Job: lặp nhiều vòng băm + nhân ma trận, in kết quả dạng JSON."""

import argparse
import json
import platform
import time

from compute import hash_chain, matrix_checksum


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

    # Bắt đầu đo thời gian xử lý
    start = time.perf_counter()

    # Lặp nhiều vòng băm SHA-256 và nhân ma trận
    for _ in range(args.rounds):
        digest = hash_chain(args.hash_n)
        checksum = matrix_checksum(args.matrix_size)

    # Tổng thời gian thực hiện
    total = time.perf_counter() - start

    # Tạo kết quả JSON
    result = {
        "machine": platform.machine(),
        "rounds": args.rounds,
        "hash_n": args.hash_n,
        "matrix_size": args.matrix_size,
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
