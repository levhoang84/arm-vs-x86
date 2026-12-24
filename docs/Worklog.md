# Worklog – Dự án arm-vs-x86

## Thông tin chung

- **Dự án:** So sánh hiệu năng ARM và x86 trên AWS EC2
- **Region:** `us-east-1`
- **Nhánh Git:** `hoang`
- **Môi trường:** AWS Academy Learner Lab
- **Thành viên:** Lê Văn Hoàng, Võ Đỗ Hoàng Việt

## Week 3 – Benchmark và phân tích kết quả

### H1–H4: Chuẩn bị môi trường benchmark

- Hoàn thiện môi trường benchmark trên AWS EC2.
- Sử dụng `t3.small` cho x86 và `t4g.small` cho ARM.
- Sử dụng máy `bench-loadgen` làm máy phát tải.
- Kiểm tra endpoint `/health` trên cả hai kiến trúc.
- Chuẩn bị công cụ `wrk` và quy trình chạy benchmark.

**Trạng thái:** Hoàn thành.

### H5: Xây dựng script tổng hợp kết quả

- Xây dựng `benchmark/summarize.py`.
- Đọc dữ liệu CSV của các kịch bản K1, K2 và K3.
- Tổng hợp throughput, latency và độ ổn định CV.
- Xuất báo cáo CSV và Markdown.
- Kiểm tra script bằng dữ liệu benchmark thực tế.

**Trạng thái:** Hoàn thành.

### H6: Thực hiện benchmark K3

- Chạy 5 lượt benchmark trên x86.
- Chạy 5 lượt benchmark trên ARM.
- Lưu CSV, log, thông tin health check và thông tin image.
- Kiểm tra tính hợp lệ của dữ liệu và lỗi HTTP/socket.
- Tổng hợp kết quả vào báo cáo benchmark.

**Kết quả K3:**

- x86: trung bình 9.700 requests/giây.
- ARM: trung bình 16.102 requests/giây.
- ARM có throughput cao hơn khoảng 65.99%.
- Không ghi nhận HTTP/socket error trong các lượt đo.

**Trạng thái:** Hoàn thành.

### H7: Theo dõi CloudWatch

- Kiểm tra CPU Utilization.
- Kiểm tra CPU Credit Balance và CPU Credit Usage.
- Kiểm tra Network In và Network Out.
- Lưu ảnh minh chứng trong `evidence/week3/benchmark/`.

**Lưu ý:** Một số thao tác CloudWatch bị giới hạn bởi quyền IAM của AWS Learner Lab. Không sử dụng dữ liệu không truy cập được để đưa ra kết luận.

**Trạng thái:** Hoàn thành các bước kiểm tra và lưu minh chứng có thể thực hiện.

### K1: Retest benchmark

- Thực hiện lại K1 với 5 lượt trên mỗi kiến trúc.
- Có warm-up trước mỗi lượt đo.
- Nghỉ giữa các lượt đo.
- Luân phiên thứ tự chạy x86 và ARM.
- Lưu dữ liệu riêng trong `results/retest/`.
- Không gộp dữ liệu retest với dữ liệu K1 ban đầu do khác quy trình đo.

**Kết quả retest:**

- x86: trung bình 1087.182 requests/giây.
- ARM: trung bình 1159.964 requests/giây.
- ARM cao hơn khoảng 6.69%.
- CV x86: khoảng 6.16%.
- CV ARM: khoảng 7.49%.
- Không ghi nhận HTTP/socket error.

Kết quả cho thấy ARM có throughput cao hơn trong lần retest này, nhưng CV của cả hai kiến trúc vẫn trên 5%, vì vậy cần thận trọng khi kết luận.

**Trạng thái:** Hoàn thành.

## Quản lý mã nguồn và dữ liệu

- Lưu dữ liệu benchmark K3 tại `results/raw/K3-20261224T152404Z/`.
- Lưu dữ liệu K1 retest tại `results/retest/K1-20261224T180241Z/`.
- Lưu báo cáo tổng hợp tại `results/summary/`.
- Lưu báo cáo riêng K1 retest tại `results/summary-k1-retest/`.
- Lưu ảnh minh chứng H5–H7 tại `evidence/week3/benchmark/`.

**Git commit:** `3f19557`

**Commit message:** `week3: add K3 benchmark, K1 retest and evidence`

**GitHub branch:** `hoang`

**Trạng thái:** Đã commit và push thành công.

## Công việc tiếp theo

- Hoàn thiện phân tích chi phí EC2 và EBS.
- Tính chi phí trên một triệu request cho K1 retest, K2 và K3.
- Cập nhật `docs/pricing.md` với chi phí EC2, EBS và Cost-per-million-requests.

**Trạng thái:** Đã hoàn thành phần tính toán và cập nhật tài liệu chi phí.

- Hoàn thiện minh chứng và báo cáo Week 3.
- Kiểm tra việc lưu trữ dữ liệu trên S3.
- Kiểm tra tài nguyên AWS và thực hiện dừng EC2 khi đã hoàn tất các bước cần thiết.

**Trạng thái:** Đang thực hiện.
