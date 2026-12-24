# Tổng hợp benchmark K1–K3

- Số lượt kỳ vọng: **5 lượt/kiến trúc/kịch bản**.
- Thống kê dùng trung bình và **độ lệch chuẩn mẫu** (n−1), theo `docs/benchmark-plan.md`.
- Ngưỡng cảnh báo: **CV > 5.00%**.
- Throughput trong CSV là `success_requests/giây` theo `benchmark/report.lua`.

## 1. Kết quả theo kịch bản và kiến trúc

| Kịch bản | Máy | n | req/s Mean ± SD | CV req/s | p50 Mean (ms) | p95 Mean (ms) | p99 Mean (ms) | Error rate | Trạng thái |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| K1 | x86 | 5 | 1638.816 ± 342.731 | 20.91% | 5.444 | 27.548 | 36.574 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐO LẠI: req_s, mean_ms, p95_ms |
| K1 | arm | 5 | 2002.348 ± 199.844 | 9.98% | 4.534 | 26.068 | 35.782 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐO LẠI: req_s, mean_ms, p50_ms |
| K2 | x86 | 5 | 6.141 ± 0.037 | 0.60% | 1296.152 | 1313.904 | 1386.068 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐO LẠI: p99_ms |
| K2 | arm | 5 | 13.261 ± 0.058 | 0.44% | 600.138 | 619.308 | 642.342 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐẠT NGƯỠNG CV |
| K3 | x86 | 5 | 9.700 ± 0.088 | 0.91% | 820.204 | 826.480 | 853.744 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐẠT NGƯỠNG CV |
| K3 | arm | 5 | 16.102 ± 0.114 | 0.71% | 491.664 | 524.396 | 559.392 | 0.000% | ĐỦ LƯỢT; ĐẠT (<1%); ĐO LẠI: p99_ms |

## 2. So sánh throughput ARM/x86

| Kịch bản | ARM mean req/s | x86 mean req/s | Tỷ lệ ARM/x86 | Nhận xét |
|---|---:|---:|---:|---|
| K1 | 2002.348 | 1638.816 | 1.2218 | ARM cao hơn 22.18% |
| K2 | 13.261 | 6.141 | 2.1592 | ARM cao hơn 115.92% |
| K3 | 16.102 | 9.700 | 1.6599 | ARM cao hơn 65.99% |

## 3. Kiểm tra chất lượng dữ liệu

- Mỗi lượt được đọc từ CSV do `benchmark/run.sh` tạo; script không tự tạo số liệu benchmark.
- `N/A` ở SD/CV có nghĩa là nhóm chỉ có một lượt, chưa thể tính độ lệch chuẩn mẫu.
- Nhóm có số lượt khác kỳ vọng, error rate >= 1% hoặc CV vượt ngưỡng cần được xem xét/đo lại.
- Error rate được tính bằng `(HTTP errors + socket errors) / (requests + socket errors) × 100`.
- Kết quả Processing Job JSON được tổng hợp riêng bởi `scripts/merge_jobs.py`, không trộn vào benchmark HTTP K1–K3.

## 4. Chi tiết lượt đo

- **K1/x86:** 5 lượt; run `1;2;3;4;5`; 492197 request thành công; 0 HTTP errors; 0 socket errors.
- **K1/arm:** 5 lượt; run `1;2;3;4;5`; 601499 request thành công; 0 HTTP errors; 0 socket errors.
- **K2/x86:** 5 lượt; run `1;2;3;4;5`; 1845 request thành công; 0 HTTP errors; 0 socket errors.
- **K2/arm:** 5 lượt; run `1;2;3;4;5`; 3983 request thành công; 0 HTTP errors; 0 socket errors.
- **K3/x86:** 5 lượt; run `1;2;3;4;5`; 2914 request thành công; 0 HTTP errors; 0 socket errors.
- **K3/arm:** 5 lượt; run `1;2;3;4;5`; 4837 request thành công; 0 HTTP errors; 0 socket errors.

> Chưa dùng kết quả này để kết luận kiến trúc nào tốt hơn nếu số lượt chưa đủ, CV vượt ngưỡng, error rate không đạt điều kiện hoặc điều kiện đo giữa hai máy không tương đương.
