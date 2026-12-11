"""Web API: /health, /hash, /matrix (cổng 8080).

Tham số sai KHÔNG bị âm thầm đổi về mặc định hay cắt về giới hạn: API trả HTTP 400
kèm JSON mô tả lỗi, để benchmark không vô tình đo sai kịch bản.
"""
import os
import platform
import re
import socket
import time

from flask import Flask, jsonify, request

from compute import (DEFAULT_HASH_N, DEFAULT_MATRIX, MAX_HASH_N, MAX_MATRIX, ParamError,
                     hash_chain, matrix_checksum)

app = Flask(__name__)

_DIGITS = re.compile(r"[0-9]{1,9}")  # chỉ chữ số ASCII; chặn "1_000", " 5", "１２", "-3", "1e5"


def _int_arg(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = request.args.get(name)
    if raw is None:
        return default
    if not _DIGITS.fullmatch(raw):
        raise ParamError(f"'{name}' phải là số nguyên không âm (chỉ gồm chữ số 0-9)")
    value = int(raw)
    if not minimum <= value <= maximum:
        raise ParamError(f"'{name}' phải nằm trong khoảng {minimum}..{maximum}, nhận được {value}")
    return value


def _reject_unknown(allowed: set[str]) -> None:
    unknown = sorted(set(request.args) - allowed)
    if unknown:
        raise ParamError(f"tham số không được hỗ trợ: {', '.join(unknown)} (cho phép: {', '.join(sorted(allowed)) or 'không có'})")


@app.errorhandler(ParamError)
def _bad_param(err):
    return jsonify(error="invalid_parameter", message=str(err)), 400


@app.errorhandler(404)
def _not_found(_):
    return jsonify(error="not_found"), 404


@app.errorhandler(405)
def _method_not_allowed(_):
    return jsonify(error="method_not_allowed"), 405


@app.get("/health")
def health():
    return jsonify(
        status="ok",
        machine=platform.machine(),  # x86_64 hoặc aarch64
        python=platform.python_version(),
        hostname=socket.gethostname(),
    )


@app.get("/hash")
def hash_endpoint():
    _reject_unknown({"n"})
    n = _int_arg("n", DEFAULT_HASH_N, 1, MAX_HASH_N)
    start = time.perf_counter()
    digest = hash_chain(n)
    return jsonify(n=n, digest=digest, seconds=round(time.perf_counter() - start, 6),
                   machine=platform.machine())


@app.get("/matrix")
def matrix_endpoint():
    _reject_unknown({"size"})
    size = _int_arg("size", DEFAULT_MATRIX, 1, MAX_MATRIX)
    start = time.perf_counter()
    checksum = matrix_checksum(size)
    return jsonify(size=size, checksum=checksum,
                   seconds=round(time.perf_counter() - start, 6),
                   machine=platform.machine())


if __name__ == "__main__":
    # Chỉ để chạy thử cục bộ; trong container dùng gunicorn (xem Dockerfile)
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8080)))
