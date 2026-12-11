"""Processing Job nặng CPU. In kết quả JSON ra stdout."""
import argparse
import json
import platform
import time

from compute import hash_chain, matrix_checksum


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--rounds", type=int, default=20)
    p.add_argument("--hash-n", type=int, default=200_000)
    p.add_argument("--matrix-size", type=int, default=120)
    p.add_argument("--out", default=None, help="ghi kết quả JSON ra file (tuỳ chọn)")
    args = p.parse_args()

    start = time.perf_counter()
    digest, checksum = "", 0.0
    for _ in range(args.rounds):
        digest = hash_chain(args.hash_n)
        checksum = matrix_checksum(args.matrix_size)
    elapsed = time.perf_counter() - start

    result = {
        "machine": platform.machine(),
        "python": platform.python_version(),
        "rounds": args.rounds,
        "hash_n": args.hash_n,
        "matrix_size": args.matrix_size,
        "digest": digest,
        "checksum": checksum,
        "total_seconds": round(elapsed, 4),
        "rounds_per_second": round(args.rounds / elapsed, 4),
    }
    text = json.dumps(result, indent=2)
    print(text)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
