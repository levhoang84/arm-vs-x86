"""Hàm tính toán và kiểm tra tham số dùng chung cho app.py và job.py (chỉ dùng thư viện chuẩn)."""
import hashlib
import random

# Giới hạn an toàn cho 2 GB RAM / 2 vCPU (t3.small, t4g.small)
DEFAULT_HASH_N, MAX_HASH_N = 200_000, 2_000_000
DEFAULT_MATRIX, MAX_MATRIX = 120, 300
DEFAULT_ROUNDS, MAX_ROUNDS = 20, 1000
MAX_JOB_SECONDS = 3600


class ParamError(ValueError):
    """Tham số đầu vào không hợp lệ (app trả HTTP 400, job thoát mã 2)."""


def check_int(name: str, value, minimum: int, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ParamError(f"'{name}' phải là số nguyên")
    if not minimum <= value <= maximum:
        raise ParamError(f"'{name}' phải nằm trong khoảng {minimum}..{maximum}, nhận được {value}")
    return value


def hash_chain(n: int) -> str:
    """Băm SHA-256 lặp n lần trên dữ liệu cố định. Kết quả tất định."""
    check_int("n", n, 1, MAX_HASH_N)
    data = b"arm-vs-x86-fixed-seed"
    for _ in range(n):
        data = hashlib.sha256(data).digest()
    return data.hex()


def matrix_checksum(size: int) -> float:
    """Nhân hai ma trận size x size sinh từ seed cố định, trả tổng các phần tử."""
    check_int("size", size, 1, MAX_MATRIX)
    rng = random.Random(42)
    a = [[rng.random() for _ in range(size)] for _ in range(size)]
    b = [[rng.random() for _ in range(size)] for _ in range(size)]
    bt = list(zip(*b))
    total = 0.0
    for row in a:
        for col in bt:
            total += sum(x * y for x, y in zip(row, col))
    return round(total, 6)
