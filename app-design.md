# Thiết kế ứng dụng

Người thực hiện: Việt  · Tuần 1

## 1. Mục tiêu
Một ứng dụng nhỏ, **nặng CPU, ít phụ thuộc native**, chạy giống hệt trên t3.small (x86_64) và t4g.small (ARM64) để so sánh hiệu năng và chi phí. Phần tải chủ yếu là tính toán thuần CPU, tránh I/O mạng/đĩa làm nhiễu kết quả.

## 2. Tech stack
| Thành phần | Lựa chọn | Lý do |
|---|---|---|
| Ngôn ngữ | Python 3.12 | Có wheel cho cả amd64 và arm64 |
| Web framework | Flask | Nhẹ, dễ giải thích |
| WSGI server | Gunicorn (workers = 2, bằng số vCPU) | Dùng hết 2 vCPU của máy |
| Container | `python:3.12-slim` (image chính thức, đã multi-arch) | Giảm lỗi tương thích |
| Thư viện tính toán | Chỉ thư viện chuẩn (`hashlib`, `random`) | Tránh rủi ro native trên ARM ở Phase 1 |

## 3. Endpoint (Web API, cổng 8080)
| Endpoint | Mô tả | Tham số |
|---|---|---|
| `GET /health` | Trả JSON: trạng thái, `machine` (x86_64/aarch64), phiên bản Python, hostname | không |
| `GET /hash` | Băm SHA-256 lặp N lần trên dữ liệu cố định, trả digest cuối và thời gian | `n` (mặc định 200000, tối đa 2000000) |
| `GET /matrix` | Nhân hai ma trận vuông kích thước S sinh từ seed cố định, trả checksum | `size` (mặc định 120, tối đa 300) |

Checksum và digest là **tất định** (seed cố định), nên hai kiến trúc phải cho kết quả giống nhau. Đây cũng là bước kiểm tra tính đúng đắn.

## 4. Processing Job (`job.py`)
- Chạy độc lập như batch: lặp nhiều vòng băm + nhân ma trận, in tổng thời gian và số vòng/giây ra stdout dạng JSON.
- Tham số: `--rounds` (mặc định 20), `--hash-n`, `--matrix-size`, `--out` (đường dẫn file kết quả, tuỳ chọn upload S3 ở Tuần 2).
- Giới hạn bộ nhớ: ma trận tối đa 300x300 số thực Python (~vài MB), toàn bộ tiến trình dưới ~200 MB, an toàn với 2 GB RAM.

## 5. Luồng hoạt động
1. Dev build image đa kiến trúc, push lên ECR (tag `v1`).
2. Mỗi EC2 pull image đúng kiến trúc, chạy `docker run -p 8080:8080`.
3. Máy tải gọi `/hash` và `/matrix` bằng wrk/k6; chạy `job.py` trong container.
4. CloudWatch thu metric mặc định; kết quả và log đẩy lên S3 (Tuần 2-3).

## 6. Yêu cầu phi chức năng
- Cùng một image tag cho cả hai máy.
- Không lưu trạng thái; không ghi credentials trong code hoặc image.
- Log ra stdout để dễ gom lại.
