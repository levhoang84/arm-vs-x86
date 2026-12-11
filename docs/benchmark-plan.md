# Kế hoạch benchmark

Người thực hiện: Việt  · Tuần 1 (thực hiện đo ở Tuần 3)

## 1. Mục tiêu
So sánh t3.small (x86_64) và t4g.small (ARM64) về: throughput (req/s), latency (p50/p95/p99), tỷ lệ lỗi, mức dùng CPU và **chi phí trên mỗi request**.

## 2. Công cụ và môi trường
- Công cụ tải: **wrk** (chính), dự phòng `ab` hoặc `k6` nếu wrk không build được. Chạy từ **một máy tải riêng** (hoặc máy Dev) với cùng cấu hình cho cả hai target.
- Giám sát: CloudWatch metric mặc định của EC2 (`CPUUtilization`, `NetworkIn`, `NetworkOut`, `StatusCheckFailed`, `CPUCreditBalance`, `CPUCreditUsage`). RAM cần CloudWatch Agent nếu muốn đo.
- Dữ liệu đầu vào cố định: `/hash?n=200000`, `/matrix?size=120`, `job.py --rounds 20`.

## 3. Kịch bản
| Mã | Mô tả | Lệnh mẫu |
|---|---|---|
| K1 | Tải nhẹ trên `/health` (baseline mạng) | `wrk -t2 -c20 -d60s http://<IP>:8080/health` |
| K2 | CPU-bound `/hash` | `wrk -t2 -c8 -d60s http://<IP>:8080/hash?n=200000` |
| K3 | CPU-bound `/matrix` | `wrk -t2 -c8 -d60s "http://<IP>:8080/matrix?size=120"` |
| K4 | Processing Job | `time docker run --rm <image> python job.py --rounds 20` |

## 4. Quy trình mỗi lần đo
1. Khởi động container, chạy **warm-up 30 giây** (bỏ kết quả).
2. Đo **60 giây**, lặp **5 lần** cho mỗi kịch bản và mỗi máy.
3. Nghỉ 2 phút giữa các lần để CPU credit hồi phục (hoặc dùng chế độ unlimited).
4. Thứ tự đo xen kẽ (x86, ARM, x86, ARM ...) để tránh lệch theo thời điểm.
5. Ghi lại: req/s, latency p50/p95/p99, lỗi, `CPUCreditBalance` đầu và cuối.

## 5. Xử lý CPU credit (t3/t4g là burstable)
- t3 và t4g đều dùng CPU credit. Khi hết credit, ở chế độ standard CPU bị hạ xuống mức baseline (nhiều người sẽ thấy hiệu năng sụt dần giữa lần đo).
- Phương án A (ưu tiên): bật **unlimited** cho cả hai instance (`aws ec2 modify-instance-credit-specification`), ghi nhận chi phí credit phát sinh nếu có. Chú ý t3 mặc định unlimited, t4g cũng mặc định unlimited, cần kiểm tra thực tế trên Console.
- Phương án B: để máy nghỉ đủ lâu, theo dõi `CPUCreditBalance`, chỉ đo khi balance đủ lớn.
- Ghi rõ phương án đã chọn vào báo cáo.

## 6. Thống kê
- Với mỗi (máy, kịch bản): n = 5 lần. Tính **trung bình** và **độ lệch chuẩn mẫu** (`s = sqrt(sum((xi - mean)^2) / (n-1))`) của req/s và latency.
- Báo cáo hệ số biến thiên CV = s / mean. Nếu CV > 5% thì lặp lại thêm.
- So sánh: tỉ lệ throughput ARM/x86 và khoảng dao động.

## 7. Chi phí
`cost-per-request = chi phí instance mỗi giờ / số request xử lý được mỗi giờ`
(cộng thêm EBS gp3 mỗi giờ nếu cần; giá lấy từ `docs/pricing.md` của Hoàng).
Ví dụ: nếu máy xử lý 500 req/s thì một giờ xử lý 1.800.000 request; cost-per-request = giá/giờ / 1.800.000.

## 8. Điều kiện hợp lệ
- Tỷ lệ lỗi < 1%, kết quả checksum của `/hash` và `/matrix` giống nhau giữa hai kiến trúc.
- Cùng AZ, cùng image, cùng tham số tải. Tắt máy sau mỗi phiên.
