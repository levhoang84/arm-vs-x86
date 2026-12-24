# Kết quả Benchmark – Dự án arm-vs-x86

## 1. Mục tiêu

Tài liệu này tổng hợp kết quả thực nghiệm so sánh hiệu năng giữa hai kiến trúc x86_64 và ARM64 trên AWS EC2.

Các mục tiêu chính:

- So sánh throughput và latency của Web API.
- Đánh giá khả năng xử lý các workload tính toán.
- Kiểm tra tính nhất quán của kết quả giữa hai kiến trúc.
- Đánh giá độ ổn định của các lần đo thông qua độ lệch chuẩn và CV.
- Đối chiếu hiệu năng với chi phí hạ tầng.

Các kết quả được chia thành bốn workload:

| Mã  | Workload           | Mục đích                                  |
| --- | ------------------ | ----------------------------------------- |
| K1  | `/health`          | Đo baseline API và overhead xử lý request |
| K2  | `/hash?n=200000`   | Đánh giá workload SHA-256                 |
| K3  | `/matrix?size=120` | Đánh giá workload tính toán ma trận       |
| K4  | Processing Job     | Đánh giá xử lý batch/job native           |

K1 có thêm một đợt retest với quy trình warm-up và nghỉ giữa các lượt được kiểm soát chặt hơn. Kết quả retest được báo cáo riêng, không gộp với dữ liệu K1 ban đầu.

## 2. Môi trường thực nghiệm

### 2.1. Cấu hình EC2

| Thành phần        | x86                   | ARM                   |
| ----------------- | --------------------- | --------------------- |
| Instance          | `t3.small`            | `t4g.small`           |
| Architecture      | `x86_64`              | `aarch64`             |
| vCPU              | 2                     | 2                     |
| RAM               | 2 GiB                 | 2 GiB                 |
| Availability Zone | `us-east-1a`          | `us-east-1a`          |
| Private IP        | `172.31.38.242`       | `172.31.40.168`       |
| EBS               | 20 GiB gp3            | 20 GiB gp3            |
| EC2 ID            | `i-093034d1f131e60e3` | `i-0e185a40438c39ac6` |

Hai máy sử dụng cùng ứng dụng và Docker image đa kiến trúc `v1`.

### 2.2. Docker image

ECR repository:

`189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app`

Image tag:

`v1`

Manifest digest:

`sha256:baf881c8ed986bae69e9333b7850d96549c627d82e75d33f3dc06d74ecd4717b`

Image hỗ trợ hai nền tảng:

- `linux/amd64`
- `linux/arm64`

Ứng dụng được chạy trên đúng kiến trúc của từng EC2.

Kiểm tra `/health` cho kết quả:

| Máy | Machine   | Python    |
| --- | --------- | --------- |
| x86 | `x86_64`  | `3.12.16` |
| ARM | `aarch64` | `3.12.16` |

Điều này xác nhận container được thực thi trên kiến trúc tương ứng.

### 2.3. Máy phát tải

Sử dụng EC2 `bench-loadgen` làm máy phát tải riêng:

- Instance: `t3.medium`
- Private IP: `172.31.38.82`
- Công cụ benchmark: `wrk 4.2.0`

Việc sử dụng cùng một máy phát tải giúp giữ nguyên công cụ và môi trường gửi request khi so sánh hai máy.

## 3. Phương pháp thực nghiệm

### 3.1. Các chỉ số

| Chỉ số             | Ý nghĩa                              |
| ------------------ | ------------------------------------ |
| Requests/sec       | Số request xử lý trung bình mỗi giây |
| Mean latency       | Độ trễ trung bình                    |
| P50                | Phân vị latency 50%                  |
| P95                | Phân vị latency 95%                  |
| P99                | Phân vị latency 99%                  |
| Standard deviation | Độ lệch chuẩn mẫu                    |
| CV                 | Hệ số biến thiên                     |
| Error              | Số request HTTP/socket gặp lỗi       |

CV được tính theo công thức:

`CV (%) = Standard deviation / Mean × 100`

CV càng thấp thì kết quả giữa các lần đo càng ít biến động.

### 3.2. Quy trình đo

Các workload được thực hiện trên cùng máy phát tải và sử dụng cùng ứng dụng, image, endpoint và tham số tương ứng.

Mỗi workload chính có 5 lượt đo trên mỗi kiến trúc.

Kết quả được lưu thành dữ liệu raw trước khi tổng hợp bằng:

- `benchmark/run.sh`
- `benchmark/summarize.py`

Kết quả tổng hợp được lưu trong `results/summary/`.

### 3.3. Quy trình riêng của K1 retest

K1 retest được thực hiện với quy trình kiểm soát tốt hơn:

- Warm-up 15 giây trước từng lượt đo.
- Chờ 30 giây sau warm-up.
- Đo chính thức 60 giây.
- Nghỉ 30 giây giữa các lượt đo.
- Có 5 lượt đo cho mỗi kiến trúc.
- Luân phiên thứ tự chạy x86 và ARM theo từng vòng.

Lệnh đo sử dụng:

`wrk -t2 -c20 -d60s --latency -s benchmark/report.lua`

Do quy trình khác với K1 ban đầu, không gộp hai tập dữ liệu thành một kết quả trung bình.

## 4. Kết quả K1 – Health API

### 4.1. K1 ban đầu

Dữ liệu:

`results/raw/K1-20261224T065301Z/`

| Chỉ số             |             x86 |             ARM |
| ------------------ | --------------: | --------------: |
| Mean throughput    | 1,638.816 req/s | 2,002.348 req/s |
| Standard deviation |         342.731 |         199.844 |
| CV                 |          20.91% |           9.98% |
| P50                |         5.44 ms |         4.53 ms |
| P95                |        27.55 ms |        26.07 ms |
| P99                |        36.57 ms |        35.78 ms |
| HTTP/socket errors |               0 |               0 |

ARM đạt throughput cao hơn khoảng 22.2% so với x86 trong đợt đo ban đầu.

Latency P50, P95 và P99 của ARM cũng thấp hơn.

Tuy nhiên, CV của cả hai kiến trúc đều cao, đặc biệt là x86. Điều này cho thấy các lượt đo ban đầu có biến động đáng kể.

Vì vậy, kết quả K1 ban đầu chỉ nên được xem là kết quả tham khảo, chưa đủ để đưa ra kết luận chắc chắn.

### 4.2. K1 retest

Dữ liệu:

`results/retest/K1-20261224T180241Z/`

| Chỉ số             |              x86 |              ARM |
| ------------------ | ---------------: | ---------------: |
| Mean throughput    | 1,087.1822 req/s | 1,159.9644 req/s |
| Standard deviation |         66.94447 |         86.93350 |
| CV                 |            6.16% |            7.49% |
| Mean latency       |        10.202 ms |         9.386 ms |
| Mean P50           |         5.830 ms |         5.074 ms |
| Mean P95           |        27.758 ms |        25.092 ms |
| Mean P99           |        33.912 ms |        32.280 ms |
| HTTP/socket errors |                0 |                0 |

Trong K1 retest:

- ARM có throughput cao hơn x86 khoảng 6.69%.
- ARM có mean latency thấp hơn.
- Các phân vị P50, P95 và P99 của ARM cũng thấp hơn.
- CV của cả hai máy đều giảm đáng kể so với K1 ban đầu.

Tuy nhiên, CV của cả hai vẫn lớn hơn 5%. Vì vậy, kết quả retest ổn định hơn đợt ban đầu nhưng vẫn cần thận trọng khi diễn giải.

### 4.3. Nhận xét K1

Hai đợt K1 có throughput khác nhau đáng kể. Điều này cho thấy kết quả chịu ảnh hưởng bởi điều kiện đo và quy trình thực nghiệm.

K1 retest có quy trình warm-up và nghỉ giữa các lượt rõ ràng hơn nên phù hợp hơn để tham khảo khi đánh giá baseline.

Không sử dụng kết quả K1 ban đầu và K1 retest như cùng một tập dữ liệu.

## 5. Kết quả K2 – SHA-256 Hash API

Endpoint:

`/hash?n=200000`

Dữ liệu:

`results/raw/K2-20261224T164408Z/`

| Chỉ số             |          x86 |          ARM |
| ------------------ | -----------: | -----------: |
| Mean throughput    |  6.141 req/s | 13.261 req/s |
| CV throughput      |        0.60% |        0.44% |
| P50                | 1,296.152 ms |   600.138 ms |
| P95                | 1,313.904 ms |   619.308 ms |
| P99                | 1,386.068 ms |   642.342 ms |
| HTTP/socket errors |            0 |            0 |

### Nhận xét K2

ARM đạt throughput cao hơn khoảng 115.92%, tương đương khoảng 2.16 lần x86.

Latency P50, P95 và P99 của ARM đều thấp hơn đáng kể.

CV throughput của cả hai kiến trúc đều thấp hơn 1%, cho thấy kết quả có độ biến động thấp giữa các lượt đo.

Trong workload SHA-256 này, ARM thể hiện lợi thế rõ ràng về throughput và latency.

## 6. Kết quả K3 – Matrix API

Endpoint:

`/matrix?size=120`

Dữ liệu:

`results/raw/K3-20261224T152404Z/`

| Chỉ số             |         x86 |          ARM |
| ------------------ | ----------: | -----------: |
| Mean throughput    | 9.700 req/s | 16.102 req/s |
| CV throughput      |       0.91% |        0.71% |
| P50                |  820.204 ms |   491.664 ms |
| P95                |  826.480 ms |   524.396 ms |
| P99                |  853.744 ms |   559.392 ms |
| P99 CV             |       3.01% |        6.74% |
| HTTP/socket errors |           0 |            0 |

### Nhận xét K3

ARM đạt throughput cao hơn khoảng 65.99%, tương đương khoảng 1.66 lần x86.

Các giá trị P50, P95 và P99 của ARM đều thấp hơn x86.

CV throughput của cả hai kiến trúc đều thấp hơn 1%, cho thấy throughput có độ ổn định tốt.

Tuy nhiên, CV P99 của ARM là 6.74%, cao hơn ngưỡng 5% được dùng làm mốc tham khảo trong dự án. Vì vậy, không nên kết luận rằng mọi chỉ số latency của ARM đều ổn định như nhau.

Trong workload tính toán ma trận, ARM có lợi thế rõ ràng về throughput và latency, nhưng cần lưu ý biến động ở P99.

## 7. Kết quả K4 – Processing Job

K4 đánh giá khả năng thực thi Processing Job native trên hai kiến trúc.

Tham số sử dụng:

- `--rounds 20`
- `--hash-n 200000`
- `--matrix-size 120`

Các file kết quả:

- `results/raw/job-x86_64-1.json` đến `job-x86_64-5.json`
- `results/raw/job-aarch64-1.json` đến `job-aarch64-5.json`

Kết quả tổng hợp:

`results/summary/job-summary.md`

| Máy | total_s trung bình | Độ lệch chuẩn |    CV | rounds_per_s trung bình |
| --- | -----------------: | ------------: | ----: | ----------------------: |
| x86 |            5.055 s |         0.025 | 0.50% |                   3.956 |
| ARM |            5.197 s |         0.072 | 1.39% |                   3.849 |

### Nhận xét K4

- x86 hoàn thành job nhanh hơn ARM khoảng 2.73%.
- Throughput xử lý rounds của x86 cao hơn ARM khoảng 2.78%.
- CV của cả hai kiến trúc đều thấp hơn 1.5%, cho thấy kết quả ổn định giữa các lần chạy.
- Digest và checksum khớp giữa hai kiến trúc.

Kết quả digest và checksum khớp cho thấy hai máy tạo ra kết quả tính toán nhất quán với cùng đầu vào.

Trong workload K4, x86 có lợi thế nhỏ về thời gian xử lý và throughput. Tuy nhiên, mức chênh lệch không lớn.

Lưu ý: `rounds_per_s` là tốc độ xử lý vòng lặp của Processing Job, không phải requests/sec của Web API.

## 8. Bảng tổng hợp kết quả K1–K4

| Workload        |             x86 |             ARM | Kiến trúc có lợi thế |
| --------------- | --------------: | --------------: | -------------------- |
| K1 ban đầu      | 1,638.816 req/s | 2,002.348 req/s | ARM                  |
| K1 retest       | 1,087.182 req/s | 1,159.964 req/s | ARM                  |
| K2              |     6.141 req/s |    13.261 req/s | ARM                  |
| K3              |     9.700 req/s |    16.102 req/s | ARM                  |
| K4 total_s      |         5.055 s |         5.197 s | x86                  |
| K4 rounds_per_s |           3.956 |           3.849 | x86                  |

Các kết quả cho thấy:

- ARM có lợi thế về throughput trong K1, K2 và K3.
- ARM có latency thấp hơn trong các workload API đã đo.
- x86 có thời gian xử lý K4 thấp hơn một chút.
- K4 cho thấy không phải mọi workload đều có lợi thế trên cùng một kiến trúc.

Không nên gộp các workload khác bản chất thành một chỉ số hiệu năng chung.

## 9. Giám sát tài nguyên và CloudWatch

Trong quá trình benchmark, nhóm đã thu thập ảnh minh chứng CloudWatch cho:

- CPUUtilization.
- CPUCreditUsage và CPUCreditBalance.
- NetworkIn và NetworkOut.

Các ảnh minh chứng hiện có:

- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-cpu-credit.png`
- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-cpu.png`
- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-network.png`

Tuy nhiên, tài khoản AWS Learner Lab bị explicit deny đối với quyền `cloudwatch:ListMetrics` bởi policy `voc-cancel-cred`.

Do giới hạn quyền và độ phân giải dữ liệu CloudWatch, nhóm chưa thể xác nhận đầy đủ tương quan CPU/CPU Credit chính xác cho từng cửa sổ benchmark.

Vì vậy:

- Ảnh CloudWatch được dùng làm minh chứng giám sát tài nguyên ở mức tổng quan.
- Không khẳng định chắc chắn rằng không xảy ra CPU throttling trong mọi lượt đo.
- Không sử dụng biểu đồ CloudWatch làm bằng chứng duy nhất để giải thích chênh lệch hiệu năng.
- Các giới hạn về quyền truy cập được ghi nhận như một hạn chế của môi trường thực nghiệm.

## 10. Phân tích chi phí

Chi phí được tính riêng trong tài liệu:

`docs/pricing.md`

Các giả định chính:

- `t3.small`: $0.0208/giờ.
- `t4g.small`: $0.0168/giờ.
- Một volume EBS gp3 20 GiB: $1.60/tháng.
- Một tháng quy đổi: 730 giờ.

Tài liệu pricing sử dụng cả chi phí EC2 thuần và chi phí EC2 kết hợp EBS để so sánh.

Kết quả Cost-per-1M requests được tính cho:

- K1 retest.
- K2.
- K3.

K4 được đánh giá theo chi phí ước tính cho mỗi lần hoàn thành Processing Job và được bổ sung trong `docs/pricing.md`.

Các kết quả chi phí là ước tính theo giá tham khảo, không phải hóa đơn thực tế của AWS.

## 11. Hạn chế của thực nghiệm

Một số giới hạn cần được xem xét khi diễn giải kết quả:

1. EC2 sử dụng các instance burstable thuộc họ T3 và T4g; CPU Credit có thể ảnh hưởng đến hiệu năng.
2. Quyền CloudWatch trong Learner Lab bị hạn chế, khiến việc đối chiếu metric theo chính xác từng cửa sổ benchmark chưa đầy đủ.
3. K1 ban đầu có CV cao; K1 retest có quy trình kiểm soát tốt hơn nhưng CV vẫn lớn hơn 5%.
4. K3 có CV P99 của ARM lớn hơn 5%.
5. K1, K2, K3 và K4 là các workload khác nhau, không thể so sánh trực tiếp chỉ bằng một chỉ số.
6. Chi phí sử dụng là giá On-Demand tham khảo, chưa bao gồm tất cả dịch vụ phụ trợ và các khoản phí phát sinh.

Những giới hạn này cần được nêu rõ để tránh đưa ra kết luận vượt quá dữ liệu thực nghiệm.

## 12. Kết luận

Qua các workload đã thực hiện, ARM `t4g.small` cho thấy lợi thế rõ ràng về throughput trong các bài kiểm tra Web API K1, K2 và K3.

Đặc biệt, ARM có throughput cao hơn đáng kể trong workload SHA-256 và Matrix API, đồng thời có latency thấp hơn trong các phân vị đã ghi nhận.

Ở chiều ngược lại, x86 `t3.small` có thời gian xử lý Processing Job K4 thấp hơn ARM khoảng 2.73%. Chênh lệch này không lớn nhưng cho thấy hiệu năng phụ thuộc vào đặc điểm workload.

Kết quả thực nghiệm không chứng minh rằng một kiến trúc luôn nhanh hơn kiến trúc còn lại. Việc lựa chọn x86 hay ARM cần dựa trên workload cụ thể, yêu cầu hiệu năng, độ ổn định và chi phí vận hành.

Các kết quả trong tài liệu được đối chiếu với dữ liệu raw và file tổng hợp trong repository để bảo đảm khả năng kiểm tra lại.

## 13. Đường dẫn dữ liệu và minh chứng

### Raw benchmark

- `results/raw/K1-20261224T065301Z/`
- `results/raw/K2-20261224T164408Z/`
- `results/raw/K3-20261224T152404Z/`
- `results/retest/K1-20261224T180241Z/`
- `results/raw/job-x86_64-1.json` đến `job-x86_64-5.json`
- `results/raw/job-aarch64-1.json` đến `job-aarch64-5.json`

### Summary

- `results/summary/benchmark-summary.csv`
- `results/summary/benchmark-summary.md`
- `results/summary-k1-retest/benchmark-summary.csv`
- `results/summary-k1-retest/benchmark-summary.md`
- `results/summary/job-summary.md`

### Evidence

- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-cpu-credit.png`
- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-cpu.png`
- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-network.png`

Các ảnh và dữ liệu khác được lưu theo cấu trúc thư mục `evidence/week3/` và `results/` trong repository.
