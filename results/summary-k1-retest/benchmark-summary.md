# Tổng hợp benchmark K1 retest

- Số lượt kỳ vọng: **5 lượt/kiến trúc/kịch bản**.
- Thống kê dùng trung bình và **độ lệch chuẩn mẫu** (n−1), theo `docs/benchmark-plan.md`.
- Ngưỡng cảnh báo: **CV > 5.00%**.
- Throughput trong CSV là `success_requests/giây` theo `benchmark/report.lua`.

## 1. Kết quả theo kịch bản và kiến trúc

| Kịch bản | Máy | n | req/s Mean ± SD | CV req/s | p50 Mean (ms) | p95 Mean (ms) | p99 Mean (ms) | Error rate | Trạng thái |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| K1 | x86 | 5 | 1087.182 ± 66.944 | 6.16% | 5.830 | 27.758 | 33.912 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐO LẠI: req_s, mean_ms, p95_ms, p99_ms |
| K1 | arm | 5 | 1159.964 ± 86.933 | 7.49% | 5.074 | 25.092 | 32.280 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐO LẠI: req_s, mean_ms, p95_ms, p99_ms |

## 2. So sánh throughput ARM/x86

| Kịch bản | ARM mean req/s | x86 mean req/s | Tỷ lệ ARM/x86 | Nhận xét |
|---|---:|---:|---:|---|
| K1 | 1159.964 | 1087.182 | 1.0669 | ARM cao hơn 6.69% |
| K2 | N/A | N/A | N/A | Chưa đủ dữ liệu hai kiến trúc |
| K3 | N/A | N/A | N/A | Chưa đủ dữ liệu hai kiến trúc |

## 3. Kiểm tra chất lượng dữ liệu

- Mỗi lượt được đọc từ CSV do `benchmark/run.sh` tạo; script không tự tạo số liệu benchmark.
- `N/A` ở SD/CV có nghĩa là nhóm chỉ có một lượt, chưa thể tính độ lệch chuẩn mẫu.
- Nhóm có số lượt khác kỳ vọng, error rate >= 1% hoặc CV vượt ngưỡng cần được xem xét/đo lại.
- Error rate được tính bằng `(HTTP errors + socket errors) / (requests + socket errors) × 100`.
- Kết quả Processing Job JSON được tổng hợp riêng bởi `scripts/merge_jobs.py`, không trộn vào benchmark HTTP K1–K3.

## 4. Chi tiết lượt đo

- **K1/x86:** 5 lượt; run `1;2;3;4;5`; 326443 request thành công; 0 HTTP errors; 0 socket errors.
- **K1/arm:** 5 lượt; run `1;2;3;4;5`; 348432 request thành công; 0 HTTP errors; 0 socket errors.

> Chưa dùng kết quả này để kết luận kiến trúc nào tốt hơn nếu số lượt chưa đủ, CV vượt ngưỡng, error rate không đạt điều kiện hoặc điều kiện đo giữa hai máy không tương đương.
