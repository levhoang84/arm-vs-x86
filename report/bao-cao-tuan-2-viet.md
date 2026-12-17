# Báo cáo Tuần 2: phần Ứng dụng, Triển khai, Tương thích (Việt)

## 1. Ứng dụng
Ứng dụng Flask chạy bằng Gunicorn (2 worker, mỗi worker 1 thread, bằng 2 vCPU). Có ba endpoint:
- `/health`: trả trạng thái và kiến trúc CPU.
- `/hash`: băm SHA-256 nối tiếp.
- `/matrix`: nhân hai ma trận sinh từ seed cố định.

`job.py` chạy cùng phép tính dưới dạng batch. Đầu vào cố định nên hai kiến trúc phải cho cùng digest và checksum. Phiên bản thư viện được cố định trong `requirements.txt`. Image dựa trên `python:3.12-slim`, build cho `linux/amd64` và `linux/arm64`, chạy bằng user không có quyền root.

## 2. Build và triển khai
Image được build cho hai kiến trúc bằng Docker Buildx, push lên ECR repository `arm-vs-x86-app` với tag `v1`, rồi chạy trên t3.small và t4g.small với cùng giới hạn `--cpus=2 --memory=1g`.
(Điền sau khi làm: image digest, hai instance, ảnh minh chứng.)

## 3. Kiểm thử chức năng
(Điền theo `docs/results-week2.md`: ba endpoint, job, so sánh digest/checksum, tự khởi động lại, log, CloudWatch.)

## 4. Lỗi tương thích
(Điền sau khi build và chạy thật, theo `docs/compatibility-issues.md`. Nếu không gặp lỗi, ghi rõ là không gặp và nêu cách đã kiểm tra.)

## 5. Kế hoạch Tuần 3
Benchmark Web API và Processing Job theo `docs/benchmark-plan.md`, tính throughput, latency, tỷ lệ lỗi và chi phí trên một triệu request thành công.
