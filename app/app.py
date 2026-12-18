"""Web API cho bài so sánh x86 và ARM."""
import platform
import socket
import time

from flask import Flask, abort, jsonify, request

from compute import hash_chain, matrix_checksum

app = Flask(__name__)


def int_param(name: str, default: int, maximum: int) -> int:
    try:
        value = int(request.args.get(name, default))
    except ValueError:
        abort(400, f"{name} phải là số nguyên")
    if not 1 <= value <= maximum:
        abort(400, f"{name} phải trong khoảng 1..{maximum}")
    return value


def timed(func, arg):
    start = time.perf_counter()
    result = func(arg)
    return result, round((time.perf_counter() - start) * 1000, 3)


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
    n = int_param("n", 200_000, 2_000_000)
    digest, ms = timed(hash_chain, n)
    return jsonify(n=n, digest=digest, elapsed_ms=ms)


@app.get("/matrix")
def matrix_endpoint():
    size = int_param("size", 120, 300)
    checksum, ms = timed(matrix_checksum, size)
    return jsonify(size=size, checksum=checksum, elapsed_ms=ms)
