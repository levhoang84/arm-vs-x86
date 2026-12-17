"""Tải CPU tất định, chỉ dùng thư viện chuẩn: cùng tham số -> cùng kết quả trên x86 và ARM."""
import hashlib
import random
from functools import lru_cache
from operator import mul

SEED = 42
PAYLOAD = b"arm-vs-x86" * 100  # 1000 byte cố định


def hash_chain(n: int) -> str:
    """Băm SHA-256 nối tiếp n lần, trả về digest cuối (hex)."""
    data = PAYLOAD
    for _ in range(n):
        data = hashlib.sha256(data).digest()
    return data.hex()


@lru_cache(maxsize=4)
def _matrices(size: int):
    """Sinh hai ma trận từ seed cố định; cache để chỉ đo phần nhân."""
    rng = random.Random(SEED)
    a = tuple(tuple(rng.random() for _ in range(size)) for _ in range(size))
    b = tuple(tuple(rng.random() for _ in range(size)) for _ in range(size))
    return a, b


def matrix_checksum(size: int) -> str:
    """Nhân hai ma trận size x size, trả SHA-256 của kết quả (làm tròn 6 chữ số)."""
    a, b = _matrices(size)
    columns = tuple(zip(*b))
    digest = hashlib.sha256()
    for row in a:
        for col in columns:
            digest.update(f"{sum(map(mul, row, col)):.6f};".encode())
    return digest.hexdigest()
