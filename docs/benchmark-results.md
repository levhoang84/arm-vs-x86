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

| Mã  | Workload                          | Mục đích                                                    |
| --- | --------------------------------- | ----------------------------------------------------------- |
| K1  | `/health`                         | Đo baseline kết nối HTTP (0% lỗi) và overhead phản hồi tĩnh |
| K2  | `/hash?n=200000`                  | Đánh giá workload băm mật mã SHA-256 trên Web API           |
| K3  | `/matrix?size=120`                | Đánh giá workload tính toán ma trận Python thuần trên API   |
| K4a | Processing Job (`1 worker`, `:v1`)| Đánh giá xử lý batch đơn luồng (sử dụng 1/2 vCPU)           |
| K4b | Processing Job (`2 workers`, `:v2`)| Đánh giá xử lý batch đa tiến trình khai thác đủ 2 vCPU      |

K1 có thêm đợt retest ở Tuần 3 và một phiên đo kiểm soát chặt ở Tuần 4 để xác định dứt điểm giới hạn độ ổn định CV. Các đợt đo được báo cáo tách biệt hoàn toàn, không gộp lẫn dữ liệu.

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

Image tag và manifest đa kiến trúc (`linux/amd64` và `linux/arm64`):

- **`v1`** (giữ cố định cho Web API K1–K3 và Processing Job đơn luồng K4a): `sha256:baf881c8ed986bae69e9333b7850d96549c627d82e75d33f3dc06d74ecd4717b`
- **`v2`** (bổ sung ở Tuần 4 cho Processing Job đa tiến trình 2 vCPU K4b và phép thử đối chứng GIL, bảo toàn nguyên vẹn `v1`): `sha256:8284000840cf7a263fb2fceef036448c2d1434b3179d4badf90fc0cbc9f1b394` (`evidence/week4/manifest/ecr-manifest-v2-inspect.txt`)

Cả hai image đều hỗ trợ hai nền tảng:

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

### 4.3. K1 kiểm soát chặt Tuần 4 và xác lập phạm vi áp dụng của K1

Ở Tuần 4, nhóm thực hiện thêm đúng một phiên đo K1 kiểm soát chặt từ `bench-loadgen` (`scripts/run_k1_week4.sh`: kiểm tra không có tiến trình nền, `CPUCreditBalance > 106 credits` trên CloudWatch, warm-up 60 giây mỗi máy, nghỉ 60 giây rồi đo 5 lượt × 60 giây xen kẽ x86 – ARM).

Dữ liệu:

- Raw: `results/retest-w4/K1-20270101T101546Z/`
- Tổng hợp: `results/summary-k1-week4/benchmark-summary.md`

| Chỉ số             |             x86 |             ARM |
| ------------------ | --------------: | --------------: |
| Mean throughput    | 1,503.946 req/s | 1,945.241 req/s |
| Standard deviation |         548.343 |         859.019 |
| CV                 |          36.46% |          44.16% |
| Mean P50           |        5.776 ms |        4.466 ms |
| Mean P95           |       23.186 ms |       20.920 ms |
| Mean P99           |       30.136 ms |       28.648 ms |
| Tổng request đạt   |         451,726 |         584,156 |
| HTTP/socket errors |               0 |               0 |

#### Kết luận phạm vi áp dụng và giới hạn của K1 (`/health`)

- Cả ba đợt đo K1 (ban đầu Tuần 3, retest Tuần 3 và kiểm soát Tuần 4) đều đạt tỷ lệ lỗi `0.000%` và không gộp trộn dữ liệu với nhau.
- Dữ liệu CloudWatch Tuần 4 (`evidence/week4/benchmark/cloudwatch-week4-metrics.txt`) xác nhận `CPUCreditBalance` của cả hai máy đích duy trì ở mức `106–112 credits` và `CPUSurplusCreditsCharged = 0.0`, chứng minh độ dao động CV cao **không phải do cạn CPU Credit**.
- Nguyên nhân kỹ thuật: `/health` chỉ trả chuỗi JSON tĩnh ~81 byte không có tải tính toán (thời gian xử lý sub-millisecond), chạy trên mô hình Gunicorn sync worker (`--workers 2 --threads 1`) nên thông lượng chịu chi phối trực tiếp bởi jitter lập lịch mạng ảo hóa ENA/Nitro và môi trường shared tenancy của dòng burstable `t3`/`t4g`.
- Tuân thủ nguyên tắc không lọc bỏ lượt xấu (không cherry-picking), nhóm dừng đo lặp và **chính thức xếp K1 ngoài phạm vi so sánh hiệu năng ổn định `CV < 5%`**, chỉ sử dụng K1 để xác nhận baseline kết nối HTTP `0%` lỗi.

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

## 7. Kết quả K4 – Processing Job: K4a (1 vCPU) và K4b (2 vCPU)

K4 đánh giá khả năng thực thi Processing Job tính toán (20 vòng SHA-256 `--hash-n 200000` kết hợp nhân ma trận `--matrix-size 120`) trực tiếp bên trong container trên hai kiến trúc, đối chiếu giữa chế độ đơn luồng **K4a (1 vCPU)** và chế độ đa tiến trình **K4b (đủ 2 vCPU)**.

### 7.1. K4a – Processing Job đơn luồng (1 worker – 1 vCPU, Tuần 3)

Các file kết quả (giữ nguyên 100% từ Tuần 3 trên image `:v1`):

- `results/raw/job-x86_64-1.json` đến `job-x86_64-5.json` (bỏ lượt `0` warm-up)
- `results/raw/job-aarch64-1.json` đến `job-aarch64-5.json` (bỏ lượt `0` warm-up)
- Tổng hợp: `results/summary/job-summary.md`

| Máy | total_s trung bình | Độ lệch chuẩn |    CV | rounds_per_s trung bình |
| --- | -----------------: | ------------: | ----: | ----------------------: |
| x86 |            5.055 s |         0.025 | 0.50% |                   3.956 |
| ARM |            5.197 s |         0.072 | 1.39% |                   3.849 |

Nhận xét K4a:

- Ở chế độ đơn luồng chỉ dùng 1/2 vCPU của instance, x86 hoàn thành job nhanh hơn ARM khoảng `2.73%` (`rounds_per_s` cao hơn `2.78%`), CV dưới `1.5%`, digest và checksum khớp 100%.

### 7.2. K4b – Processing Job đa tiến trình (2 workers – đủ 2 vCPU, Tuần 4) và đối chứng Python GIL

Ở Tuần 4, `app/job.py` được mở rộng trên image `:v2` với `--workers 2 --executor process` (`ProcessPoolExecutor` chia 20 vòng song song cho 2 tiến trình độc lập, 1 lượt warm-up `0` + 5 lượt chính thức `1..5`).

Các file kết quả:

- Raw: `results/raw-k4-2vcpu/job-x86_64-1..5.json` và `results/raw-k4-2vcpu/job-aarch64-1..5.json`
- Tổng hợp: `results/summary/job-2vcpu-summary.md`
- Kiểm chứng CPU container: `evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.txt` và `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.txt`
- Đối chứng Python GIL (`--executor thread`): `evidence/week4/benchmark/gil-check-thread-x86_64.json` và `evidence/week4/benchmark/gil-check-thread-aarch64.json`

| Chế độ & Kiến trúc                      | total_s trung bình | Độ lệch chuẩn |    CV | rounds_per_s | Speedup vs K4a | Container `CPU %` (`docker stats`) |
| --------------------------------------- | -----------------: | ------------: | ----: | -----------: | -------------: | ---------------------------------: |
| **K4b `process`** – x86 (`t3.small`)    |        **5.090 s** |         0.050 | 0.98% |        3.930 |          0.99× |                        **198.37%** |
| **K4b `process`** – ARM (`t4g.small`)   |        **2.722 s** |         0.035 | 1.30% |    **7.350** |      **1.91×** |                        **200.90%** |
| *Đối chứng GIL `thread`* – x86 (1 lượt) |            5.214 s |             – |     – |        3.836 |          0.97× |                    Bị giới hạn GIL |
| *Đối chứng GIL `thread`* – ARM (1 lượt) |            6.003 s |             – |     – |        3.332 |          0.87× |                    Bị giới hạn GIL |

Chi tiết 5 lượt đo chính thức K4b (`--workers 2 --executor process`):

| Lượt | x86 `total_s` | x86 `rounds_per_s` | ARM `total_s` | ARM `rounds_per_s` | Digest & Checksum |
| :--: | ------------: | -----------------: | ------------: | -----------------: | :---------------- |
|  1   |       5.131 s |              3.898 |       2.694 s |              7.423 | Khớp chuẩn 100%   |
|  2   |       5.059 s |              3.953 |       2.703 s |              7.400 | Khớp chuẩn 100%   |
|  3   |       5.061 s |              3.952 |       2.716 s |              7.364 | Khớp chuẩn 100%   |
|  4   |       5.042 s |              3.966 |       2.783 s |              7.187 | Khớp chuẩn 100%   |
|  5   |       5.155 s |              3.880 |       2.712 s |              7.376 | Khớp chuẩn 100%   |

### 7.3. Giải thích bản chất kiến trúc giữa K4a (1 vCPU) và K4b (2 vCPU)

- **Tác động của Python GIL (`thread` vs `process`):** Trong CPython 3.12, vòng lặp nhân ma trận Python thuần giữ chặt GIL khiến 2 luồng `ThreadPoolExecutor` không thể chạy song song trên 2 nhân mà còn chậm hơn đơn luồng (`6.003 s` so với `5.197 s` trên ARM). Dùng `ProcessPoolExecutor` tách 2 tiến trình độc lập giúp cả hai máy khai thác trọn 2 vCPU (`198.37%` và `200.90%` CPU trong `docker stats`).
- **Nhân vật lý thật (Graviton2) so với Siêu phân luồng SMT (`t3.small`):**
  - Trên `t4g.small` (AWS Graviton2 – Arm Neoverse N1), 2 vCPU là **2 nhân vật lý độc lập (physical cores)** nên khi chạy 2 tiến trình K4b, tốc độ tăng gần tuyến tính (**`1.91×`**, hiệu suất song song `95.5%`), kéo thời gian hoàn thành từ `5.197 s` xuống **`2.722 s`** (nhanh hơn x86 **`46.52%`**, tốc độ xử lý vòng lặp `rounds_per_s` cao hơn **`+87.02%`**).
  - Trên `t3.small` (Intel Xeon), 2 vCPU là **2 luồng Hyper-Threading (SMT) chia sẻ chung 1 nhân vật lý duy nhất**. Ở K4a đơn luồng, 1 tiến trình hưởng trọn nhân vật lý Xeon xung nhịp Turbo cao (`5.055 s`); nhưng khi chạy 2 tiến trình CPU-bound 100% cùng lúc ở K4b, hai luồng SMT tranh chấp trực tiếp các khối ALU/FPU của nhân vật lý đó khiến tổng thời gian hoàn thành không giảm (`5.090 s`, `Speedup = 0.99×`).
- Kết quả này giải thích thống nhất hoàn toàn sự đối lập giữa K4a đơn luồng (x86 nhanh hơn nhẹ `2.73%`) và các kịch bản đa tiến trình 2 workers gồm K2 (`ARM +115.92%`), K3 (`ARM +65.99%`) và K4b (`ARM +87.02% rounds/s`).

## 8. Bảng tổng hợp kết quả toàn khóa (K1–K4b)

| Workload                        |             x86 |             ARM | CV (x86 / ARM)    | Đánh giá & Kiến trúc có lợi thế                      |
| ------------------------------- | --------------: | --------------: | :---------------- | ---------------------------------------------------- |
| K1 ban đầu (Tuần 3)             | 1,638.816 req/s | 2,002.348 req/s | 20.91% / 9.98%    | Ngoài phạm vi ổn định `CV < 5%` (0% lỗi)             |
| K1 retest (Tuần 3)              | 1,087.182 req/s | 1,159.964 req/s | 6.16% / 7.49%     | Ngoài phạm vi ổn định `CV < 5%` (0% lỗi)             |
| K1 kiểm soát (Tuần 4)           | 1,503.946 req/s | 1,945.241 req/s | 36.46% / 44.16%   | Ngoài phạm vi ổn định `CV < 5%` (0% lỗi)             |
| **K2 (`/hash`, 2 workers)**     |     6.141 req/s |    13.261 req/s | 0.60% / 0.44%     | **ARM** (`+115.92%` throughput)                      |
| **K3 (`/matrix`, 2 workers)**   |     9.700 req/s |    16.102 req/s | 0.91% / 0.71%     | **ARM** (`+65.99%` throughput)                       |
| **K4a (1 worker – 1 vCPU)**     |         5.055 s |         5.197 s | 0.50% / 1.39%     | **x86** (nhanh hơn nhẹ `2.73%` đơn luồng)            |
| **K4b (2 workers – 2 vCPU)**    |         5.090 s |     **2.722 s** | 0.98% / 1.30%     | **ARM** (nhanh hơn `46.52%`, `+87.02% rounds_per_s`) |

Các kết quả cho thấy:

- Với mọi workload tính toán CPU-bound khai thác đủ 2 vCPU bằng đa tiến trình (K2, K3, K4b), ARM Graviton2 đều đạt độ ổn định rất cao (`CV < 1.5%`) và vượt trội mạnh mẽ so với x86 nhờ 2 nhân vật lý độc lập.
- Ở chế độ đơn luồng chỉ dùng 1 vCPU (K4a), x86 hoàn thành nhanh hơn nhẹ `2.73%`.
- Endpoint tĩnh `/health` (K1) xác nhận kết nối `0%` lỗi nhưng nằm ngoài phạm vi so sánh ổn định `CV < 5%`.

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

Ở Tuần 4, nhóm bổ sung kiểm chứng thực tế ở hai tầng cho đợt đo K4b (2 vCPU) và K1 kiểm soát (`2027-01-01T08:00:00Z – 12:00:00Z`):

- **Tầng container (`docker stats --no-stream`):** Xác nhận container K4b sử dụng `198.37%` CPU trên `bench-x86` và `200.90%` CPU trên `bench-arm` (`evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.txt`, `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.txt`).
- **Tầng EC2 (`aws cloudwatch get-metric-statistics`):** Dù `cloudwatch:ListMetrics` bị giới hạn bởi policy Learner Lab, truy vấn trực tiếp theo tên metric chuẩn (`evidence/week4/benchmark/cloudwatch-week4-metrics.txt`, `evidence/week4/benchmark/k4-2vcpu-cloudwatch-cpu.png`) xác nhận `CPUCreditBalance` tăng đều từ `~55` lên `~112.9 credits` và `CPUSurplusCreditsCharged = 0.0` trên cả 3 instance.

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

Qua hệ thống thực nghiệm đối chứng từ K1 đến K4b trên `t3.small` (`x86_64`) và `t4g.small` (`ARM64` Graviton2):

1. **Khi khai thác đủ 2 vCPU bằng mô hình đa tiến trình (K2, K3 và K4b):** ARM `t4g.small` vượt trội rõ rệt và ổn định (`CV < 1.5%`) trên mọi bài đo nặng CPU — đạt throughput cao hơn `115.92%` ở K2 (`/hash`), cao hơn `65.99%` ở K3 (`/matrix`), và hoàn thành Batch Job K4b nhanh hơn `46.52%` (`2.722 s` so với `5.090 s`, tăng tốc `1.91×` nhờ 2 nhân vật lý Graviton2 thật so với 1 nhân / 2 luồng SMT của `t3.small`).
2. **Khi chỉ chạy đơn luồng 1 vCPU (K4a):** x86 `t3.small` hoàn thành nhanh hơn nhẹ `2.73%` (`5.055 s` so với `5.197 s`), dù chi phí ước tính mỗi job trên ARM vẫn thấp hơn `15.08%`.
3. **Giới hạn phạm vi endpoint nhẹ (K1 `/health`):** Đạt `0%` lỗi kết nối trên toàn bộ các đợt đo nhưng độ biến thiên tự nhiên sub-millisecond vượt ngưỡng `CV < 5%`, nên được tách riêng khỏi phạm vi kết luận hiệu năng ổn định.

Kết quả thực nghiệm chứng minh hiệu năng và tỷ lệ hiệu năng/chi phí phụ thuộc trực tiếp vào khả năng song song hóa vượt GIL và cấu trúc nhân vật lý của từng dòng instance. Các con số trong tài liệu khớp hoàn toàn với dữ liệu CSV/JSON gốc và các bảng tổng hợp trong repository.

## 13. Đường dẫn dữ liệu và minh chứng

### Raw benchmark

- `results/raw/K1-20261224T065301Z/`
- `results/raw/K2-20261224T164408Z/`
- `results/raw/K3-20261224T152404Z/`
- `results/retest/K1-20261224T180241Z/`
- `results/retest-w4/K1-20270101T101546Z/`
- `results/raw/job-x86_64-1.json` đến `job-x86_64-5.json` và `results/raw/job-aarch64-1.json` đến `job-aarch64-5.json` (K4a – 1 vCPU)
- `results/raw-k4-2vcpu/job-x86_64-1.json` đến `job-x86_64-5.json` và `results/raw-k4-2vcpu/job-aarch64-1.json` đến `job-aarch64-5.json` (K4b – 2 vCPU)

### Summary

- `results/summary/benchmark-summary.csv` & `results/summary/benchmark-summary.md`
- `results/summary-k1-retest/benchmark-summary.csv` & `results/summary-k1-retest/benchmark-summary.md`
- `results/summary-k1-week4/benchmark-summary.csv` & `results/summary-k1-week4/benchmark-summary.md`
- `results/summary/job-summary.md` (K4a – 1 vCPU)
- `results/summary/job-2vcpu-summary.md` (K4b – 2 vCPU)

### Evidence

- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-cpu-credit.png`
- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-cpu.png`
- `evidence/week3/benchmark/2026-12-24_H7-cloudwatch-network.png`
- `evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.txt` & `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.txt`
- `evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.jpg` & `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.jpg`
- `evidence/week4/benchmark/gil-check-thread-x86_64.json` & `evidence/week4/benchmark/gil-check-thread-aarch64.json`
- `evidence/week4/benchmark/k4b-arm-runs-and-gil-check.jpg`
- `evidence/week4/benchmark/cloudwatch-week4-metrics.txt` & `evidence/week4/benchmark/k4-2vcpu-cloudwatch-cpu.png`

Các ảnh và dữ liệu khác được lưu theo cấu trúc thư mục `evidence/week3/` và `results/` trong repository.
