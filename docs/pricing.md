# AWS Pricing – Dự án arm-vs-x86

- **Ngày tra cứu/ghi nhận:** 2026-12-11
- **Region:** `us-east-1` (US East – N. Virginia)
- **Đơn vị tiền tệ:** USD
- **Mô hình EC2:** Linux/Unix, Shared tenancy, On-Demand
- **Nguồn giá EC2 chính:** màn hình chọn Instance type trong AWS Academy Learner Lab của nhóm, chụp ngày 2026-12-11.

## 1. EC2 On-Demand – t3.small và t4g.small

Ảnh chụp màn hình Instance type trong Learner Lab hiển thị:

| Instance    | Kiến trúc         | vCPU |   RAM | Linux On-Demand |
| ----------- | ----------------- | ---: | ----: | --------------: |
| `t3.small`  | x86_64            |    2 | 2 GiB | **$0.0208/giờ** |
| `t4g.small` | ARM64 (Graviton2) |    2 | 2 GiB | **$0.0168/giờ** |

Cả hai có cùng số vCPU và RAM. `t4g.small` có giá hiển thị thấp hơn trong ảnh Learner Lab.

### Ước tính theo 730 giờ/tháng

Công thức:

`Chi phí tháng = Giá mỗi giờ × Số giờ sử dụng`

| Instance    |    Tính toán | Chi phí ước tính |
| ----------- | -----------: | ---------------: |
| `t3.small`  | 0.0208 × 730 | **$15.18/tháng** |
| `t4g.small` | 0.0168 × 730 | **$12.26/tháng** |

- Chênh lệch: `$0.0208 - $0.0168 = $0.0040/giờ`.
- Tiết kiệm theo tháng: khoảng `$2.92` nếu chạy liên tục 730 giờ.
- Tỷ lệ thấp hơn: `($0.0040 / $0.0208) × 100 ≈ 19.23%`.

Đây là so sánh giá instance, chưa bao gồm EBS, địa chỉ IPv4, truyền dữ liệu, CloudWatch, thuế hoặc phí CPU credit vượt mức.

## 2. EBS gp3

### Chi phí lưu trữ EBS gp3

Các máy EC2 sử dụng volume EBS gp3 có dung lượng 20 GiB mỗi máy.

| Máy EC2         | Dung lượng | Loại volume      | Chi phí/tháng |
| --------------- | ---------: | ---------------- | ------------: |
| `bench-x86`     |     20 GiB | gp3              |         $1.60 |
| `bench-arm`     |     20 GiB | gp3              |         $1.60 |
| `bench-loadgen` |     20 GiB | gp3              |         $1.60 |
| **Tổng cộng**   | **60 GiB** | **3 volume gp3** |     **$4.80** |

Giả định giá EBS gp3 là $0.08/GB-tháng và thời gian tính toán là 730 giờ/tháng.

Trong phép so sánh hai máy benchmark, chỉ tính hai volume của `bench-x86` và `bench-arm`, tương ứng $3.20/tháng. Volume của `bench-loadgen` được ghi nhận riêng, không cộng vào chi phí so sánh hai kiến trúc.

## 3. Amazon S3

Bucket hiện tại: `arm-vs-x86-hoang-189674884472`.

- Storage class dự kiến: S3 Standard (general purpose bucket).
- S3 tính phí theo dung lượng lưu trữ trung bình trong tháng, request và data transfer phù hợp.
- Mức tham khảo thường dùng cho S3 Standard tại US East (N. Virginia): **$0.023/GB-tháng** cho 50 TB đầu tiên.
- PUT/COPY/POST/LIST và GET có đơn giá theo 1.000 request; DELETE request không tính phí.
- Upload từ Internet vào S3 thường không tính phí data transfer in; data transfer out và các luồng liên vùng có thể phát sinh phí theo điều kiện áp dụng.

Với bucket chỉ lưu vài file log/kết quả benchmark nhỏ, chi phí lưu trữ dự kiến rất thấp. Không ghi một tổng phí S3 cố định khi chưa biết dung lượng và số request thực tế.

Công thức ước tính đơn giản:

`S3 storage cost = Average GB stored × Price per GB-month`

Cộng thêm request charges và data transfer nếu có.

## 4. Amazon ECR – Private Repository

Repository: `arm-vs-x86-app`  
URI: `189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app`

- ECR private repository tính phí theo dung lượng image/artifact lưu trữ.
- Mức tham khảo: **$0.10/GB-tháng**.
- Data transfer từ ECR sang dịch vụ AWS trong cùng Region (ví dụ EC2 cùng `us-east-1`) được AWS nêu là miễn phí.
- Data transfer liên Region hoặc ra Internet có thể phát sinh phí.
- AWS nêu ưu đãi 500 MB/tháng cho private repository trong một năm đối với khách hàng ECR mới đủ điều kiện; không mặc định rằng tài khoản Learner Lab chắc chắn được hưởng ưu đãi này.

## 5. CPU Credit – T3/T4g Unlimited

Hai EC2 benchmark được cấu hình ở chế độ CPU credit `Unlimited`:

| Instance  | Instance type | Credit mode |
| --------- | ------------- | ----------- |
| bench-x86 | t3.small      | Unlimited   |
| bench-arm | t4g.small     | Unlimited   |

Khi sử dụng chế độ Unlimited, nếu CPU credit usage vượt mức baseline và phát sinh surplus credits, AWS có thể tính phí bổ sung.

Giá surplus CPU credit được tham khảo:

| Họ instance | Phí surplus CPU credit |
| ----------- | ---------------------: |
| T3          |        $0.05/vCPU-hour |
| T4g         |        $0.04/vCPU-hour |

### 5.1. Kiểm tra surplus credit bằng CloudWatch

Truy vấn CloudWatch cho hai instance trong khoảng
2026-12-24T00:00:00Z đến 2026-12-25T00:00:00Z,
với chu kỳ 300 giây, sử dụng hai metric:

- `CPUSurplusCreditBalance`
- `CPUSurplusCreditsCharged`

Kết quả: tất cả datapoint được CloudWatch trả về của cả hai metric
trên cả hai instance đều có giá trị `0.0`.

Do đó, trong phạm vi dữ liệu CloudWatch đã truy vấn,
không ghi nhận surplus CPU credit hoặc surplus credit bị tính phí.
Khoản phí surplus CPU credit không được cộng vào ước tính benchmark
cho khoảng thời gian này.

Lưu ý: kết quả metric không thay thế hóa đơn AWS và không chứng minh
tổng chi phí tài khoản bằng 0.

Bằng chứng: `evidence/week3/infrastructure/2026-12-25_H12-cpu-surplus-summary.md`
và các file JSON H12 cùng thư mục.

## 6. Công thức Cost-per-request

Theo yêu cầu đề tài:

`Cost-per-request = Chi phí instance mỗi giờ / Số request xử lý được mỗi giờ`

Nếu tính thêm EBS hoặc chi phí hạ tầng khác:

`Hourly infrastructure cost = EC2 hourly cost + (EBS monthly cost / hours in month) + other hourly-equivalent charges`

`Cost-per-request = Hourly infrastructure cost / Requests processed per hour`

### Ước tính Cost-per-million-requests từ benchmark Week 3

Chi phí EC2 và EBS được quy đổi theo 730 giờ/tháng.

| Hạ tầng           |   EC2/giờ |   EBS/giờ |  Tổng/giờ |
| ----------------- | --------: | --------: | --------: |
| x86 (`t3.small`)  | $0.020800 | $0.002192 | $0.022992 |
| ARM (`t4g.small`) | $0.016800 | $0.002192 | $0.018992 |

Chi phí trên một triệu request được tính bằng:

`Cost/1M = Hourly infrastructure cost / (Throughput × 3600) × 1,000,000`

| Kịch bản  | x86 ($/1M requests) | ARM ($/1M requests) |
| --------- | ------------------: | ------------------: |
| K1 retest |            0.005874 |            0.004548 |
| K2        |            1.039994 |            0.397820 |
| K3        |            0.658413 |            0.327630 |

**Phạm vi tính toán:**

- Bao gồm chi phí EC2 và một volume EBS gp3 20 GiB cho mỗi máy benchmark.
- Không bao gồm máy LoadGen, S3, ECR, IPv4, data transfer và thuế. Phí CPU surplus không được cộng vào ước tính; CloudWatch không ghi nhận khoản charged trong khoảng thời gian H12 đã kiểm tra.
- **Lưu ý phạm vi ổn định của K1 (`/health`):** Ở cả đợt K1 retest Tuần 3 (`CV = 6.16%` trên x86; `7.49%` trên ARM) và phiên đo kiểm soát chặt Tuần 4 (`1503.946 req/s`, `CV = 36.46%` trên x86; `1945.241 req/s`, `CV = 44.16%` trên ARM; tỷ lệ lỗi HTTP/socket `0.000%`), độ biến thiên tự nhiên của endpoint I/O nhẹ sub-millisecond trên dòng burstable shared-tenancy (`t3`/`t4g`) đều vượt ngưỡng thiết kế `CV < 5%`. Vì vậy, số liệu `Cost/1M` của K1 chỉ giữ vai trò tham khảo baseline kết nối HTTP 0% lỗi, **không dùng làm cơ sở kết luận so sánh hiệu năng – chi phí ổn định**.
- K2 và K3 sử dụng dữ liệu benchmark gốc đã đạt chuẩn ổn định (`CV < 1%`), trong đó ARM giúp giảm chi phí trên một triệu request lần lượt **61.75%** ở K2 và **50.24%** ở K3 so với x86.

Đây là ước tính dựa trên giá On-Demand và throughput đo được, không phải chi phí thực tế trên hóa đơn AWS. Kết quả có thể thay đổi theo mức sử dụng tài nguyên và giá dịch vụ tại thời điểm chạy.

### 6.2. Chi phí ước tính cho Processing Job K4a (Đơn luồng – 1 vCPU)

K4a (baseline Tuần 3, `job.py` mặc định `--workers 1`) sử dụng thời gian hoàn thành Processing Job trung bình (20 vòng SHA-256 `n=200000` + nhân ma trận `120×120`) khi chạy đơn luồng để ước tính chi phí cho một lần chạy job.

Kết quả benchmark:

| Máy               | Thời gian trung bình/job |
| ----------------- | -----------------------: |
| x86 (`t3.small`)  |               5.055 giây |
| ARM (`t4g.small`) |               5.197 giây |

Chi phí hạ tầng theo giờ, bao gồm EC2 và một volume EBS gp3 20 GiB:

| Máy | EC2/giờ | EBS quy đổi/giờ |  Tổng/giờ |
| --- | ------: | --------------: | --------: |
| x86 | $0.0208 |       $0.002192 | $0.022992 |
| ARM | $0.0168 |       $0.002192 | $0.018992 |

Công thức:

`Cost per job = Hourly infrastructure cost × (Average job duration in seconds / 3600)`

Kết quả:

| Máy | Thời gian/job | Chi phí ước tính/job |
| --- | ------------: | -------------------: |
| x86 |    5.055 giây |          $0.00003228 |
| ARM |    5.197 giây |          $0.00002742 |

Nhận xét:

- x86 hoàn thành Processing Job nhanh hơn ARM khoảng 2.73%.
- ARM có chi phí ước tính cho mỗi job thấp hơn khoảng 15.08%.
- Mặc dù ARM mất nhiều thời gian hơn một chút ở chế độ 1 luồng, mức giá EC2 theo giờ thấp hơn giúp chi phí trên mỗi job vẫn thấp hơn.

### 6.3. Chi phí ước tính cho Processing Job K4b (Đa tiến trình – 2 vCPU) và đối chiếu K4a

Ở Tuần 4, nhóm bổ sung biến thể **K4b** (`job.py --rounds 20 --hash-n 200000 --matrix-size 120 --workers 2 --executor process` trên image `:v2`) nhằm khai thác trọn vẹn **2 vCPU** của cả hai instance (`docker stats` xác nhận mức sử dụng CPU container đạt `198.37%` trên x86 và `200.90%` trên ARM).

Vì người dùng vẫn trả tiền thuê toàn bộ instance 2 vCPU + 1 EBS gp3 20 GiB theo giờ dù chỉ dùng 1 hay đủ 2 vCPU, đơn giá hạ tầng theo giờ giữ nguyên (`$0.022992/giờ` cho x86 và `$0.018992/giờ` cho ARM).

Bảng đặt cạnh đối chiếu trực tiếp **K4a (1 vCPU)** và **K4b (2 vCPU)**:

| Biến thể            | Máy               | Tổng hạ tầng/giờ | Mean `total_s` (CV) | `rounds/s` | Speedup so với 1 vCPU | Chi phí ước tính/job | Chi phí / 1 triệu job |
| ------------------- | ----------------- | ---------------: | ------------------: | ---------: | --------------------: | -------------------: | --------------------: |
| **K4a (1 worker)**  | x86 (`t3.small`)  |        $0.022992 |  5.055 giây (0.50%) |      3.956 |                 1.00× |          $0.00003228 |                $32.28 |
| **K4a (1 worker)**  | ARM (`t4g.small`) |        $0.018992 |  5.197 giây (1.39%) |      3.849 |                 1.00× |          $0.00002742 |                $27.42 |
| **K4b (2 workers)** | x86 (`t3.small`)  |        $0.022992 |  5.090 giây (0.98%) |      3.930 |                 0.99× |      **$0.00003251** |            **$32.51** |
| **K4b (2 workers)** | ARM (`t4g.small`) |        $0.018992 |  2.722 giây (1.30%) |      7.350 |             **1.91×** |      **$0.00001436** |            **$14.36** |

Phân tích hiệu quả chi phí và bản chất kiến trúc:

- **Tối ưu hóa chi phí nội tại trên ARM (`-47.62%` mỗi job):** Khi chuyển từ K4a (1 worker) sang K4b (2 workers đa tiến trình vượt GIL), `t4g.small` sử dụng **2 nhân vật lý AWS Graviton2 (Neoverse N1) độc lập** nên đạt hệ số tăng tốc `1.91×` (hiệu suất song song `95.46%`), rút ngắn thời gian hoàn thành từ `5.197 giây` xuống `2.722 giây`. Nhờ không tốn thêm chi phí thuê máy mỗi giờ, chi phí thực tế cho mỗi job trên ARM giảm mạnh từ `$0.00002742` xuống **`$0.00001436`** (tiết kiệm **47.62%**).
- **Giới hạn SMT trên `t3.small` x86 (`+0.69%` mỗi job):** Trên `t3.small`, 2 vCPU thực chất là **2 luồng siêu phân luồng (Hyper-Threading / SMT) chia sẻ chung 1 nhân vật lý Intel Xeon duy nhất**. Ở K4a đơn luồng, 1 luồng độc chiếm trọn nhân vật lý xung nhịp Turbo cao nên hoàn thành trong `5.055 giây`. Khi chạy K4b với 2 tiến trình tính toán 100% CPU cùng lúc, 2 luồng SMT tranh chấp trực tiếp các khối thực thi ALU/FPU của cùng một nhân vật lý, khiến thời gian hoàn thành không giảm (`5.090 giây`, Speedup `0.99×`) và chi phí mỗi job giữ ở mức **`$0.00003251`**.
- **Chênh lệch ARM so với x86 khi khai thác đủ 2 vCPU (`-55.83%` mỗi job):** Ở chế độ K4b tận dụng toàn bộ tài nguyên instance đã thuê, ARM vừa hoàn thành job nhanh hơn x86 **46.52%** (`2.722 giây` so với `5.090 giây`), vừa có đơn giá hạ tầng/giờ thấp hơn **17.40%**, tạo ra lợi thế kép giúp chi phí trên mỗi job của `t4g.small` thấp hơn `t3.small` tới **55.83%** (`$14.36` so với `$32.51` cho mỗi 1 triệu job).

Đây là ước tính dựa trên giá On-Demand và chi phí một volume EBS 20 GiB cho mỗi máy benchmark. Chưa bao gồm máy LoadGen, S3, ECR, IPv4, data transfer và thuế. Phí CPU surplus không được cộng vào ước tính; CloudWatch không ghi nhận khoản charged trong các khoảng thời gian kiểm tra. Kết quả không phải hóa đơn AWS thực tế.

### 6.4. Tổng hợp Trade-off Hiệu năng – Chi phí theo từng loại tải

| Kịch bản & Loại tải | Mô hình thực thi | Chênh lệch Hiệu năng (ARM vs x86) | Chênh lệch Chi phí đơn vị (ARM vs x86) | Đánh giá Trade-off & Khuyến nghị lựa chọn |
| :--- | :--- | :--- | :--- | :--- |
| **K1 (`/health`)**<br>Web API I/O rất nhẹ | Gunicorn 2 workers (`:v1`) | Không kết luận (`CV > 5%` ở cả Tuần 3 & Tuần 4; `0%` lỗi) | Ngoài phạm vi so sánh ổn định *(tham khảo W3: -22.57%)* | Phản hồi sub-ms chịu chi phối bởi nhiễu lập lịch mạng ảo hóa shared tenancy. Chỉ dùng xác nhận baseline kết nối, không chọn kiến trúc chỉ dựa trên `/health`. |
| **K2 (`/hash`)**<br>Web API băm mật mã | Gunicorn 2 workers (`:v1`) | ARM đạt `13.261` vs `6.141 req/s` (**+115.92%**) | `$0.397820` vs `$1.039994` / 1M req (**-61.75%**) | **ARM vượt trội kép:** Nhờ tập lệnh phần cứng SHA-256 trên 2 nhân vật lý Graviton2 + giá thuê rẻ hơn, ARM cắt giảm hơn 61% chi phí mỗi triệu request. |
| **K3 (`/matrix`)**<br>Web API tính toán Python | Gunicorn 2 workers (`:v1`) | ARM đạt `16.102` vs `9.700 req/s` (**+65.99%**) | `$0.327630` vs `$0.658413` / 1M req (**-50.24%**) | **ARM tối ưu rõ rệt:** Vòng lặp Python thuần chạy đa tiến trình trên 2 nhân vật lý thật của `t4g.small` giúp giảm một nửa chi phí xử lý so với `t3.small`. |
| **K4a (`job.py` 1w)**<br>Batch Job đơn luồng | 1 tiến trình Python (`:v1`, 1/2 vCPU) | x86 nhanh hơn nhẹ: `5.055 s` vs `5.197 s` (**x86 +2.73%**) | `$0.00002742` vs `$0.00003228` / job (**ARM -15.08%**) | **Trade-off kinh điển:** Nếu ứng dụng bị khóa cứng ở đơn luồng và ưu tiên độ trễ đơn luồng tuyệt đối thì x86 nhỉnh hơn nhẹ; nhưng nếu tối ưu chi phí/job thì ARM vẫn rẻ hơn 15.08%. |
| **K4b (`job.py` 2w)**<br>Batch Job đa tiến trình | `ProcessPoolExecutor` 2 workers (`:v2`, đủ 2 vCPU) | ARM nhanh hơn mạnh: `2.722 s` vs `5.090 s` (**ARM -46.52% thời gian / +87.02% rounds/s**) | `$0.00001436` vs `$0.00003251` / job (**ARM -55.83%**) | **Điểm tối ưu cao nhất:** Thiết kế đa tiến trình vượt GIL để ăn đủ 2 vCPU biến `t4g.small` thành lựa chọn áp đảo cả về tốc độ lẫn chi phí (-55.83% vs x86, -47.62% vs K4a). |

**Kết luận khuyến nghị từ góc độ Chi phí – Hạ tầng:**

1. **Khi nào nên ưu tiên chọn Graviton ARM (`t4g.small`):** Các Web API chạy đa worker (Gunicorn/Uvicorn/Node cluster) và các Batch/Data Processing Job có thể chia song song đa tiến trình (`multiprocessing` / `ProcessPoolExecutor`) và sử dụng hệ sinh thái thư viện hỗ trợ sẵn `linux/arm64`. Ở phân khúc 2 vCPU, việc `t4g.small` cung cấp 2 nhân vật lý thật với giá On-Demand thấp hơn 19.23% (hạ tầng kèm EBS thấp hơn 17.40%) mang lại mức tiết kiệm thực tế **50% – 62%** trên mỗi đơn vị công việc.
2. **Khi nào cần cân nhắc giữ x86 (`t3.small` hoặc dòng `c6i`/`m6i`):** Khi tác vụ bắt buộc chạy đơn luồng hoàn toàn cần xung nhịp Turbo đơn nhân cao, hoặc phụ thuộc vào binary/thư viện C/C++ đóng gói độc quyền chỉ có bản `x86_64` mà chi phí port/biên dịch sang ARM64 vượt quá phần tiết kiệm hạ tầng.

## 7. Minh chứng

- `evidence/week1/2026-12-11_pricing-t3-t4g.png` – giá t3.small và t4g.small hiển thị trong Learner Lab.
