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
- K1 sử dụng dữ liệu retest riêng; không gộp với K1 ban đầu.
- K2 và K3 sử dụng dữ liệu benchmark gốc.

Đây là ước tính dựa trên giá On-Demand và throughput đo được, không phải chi phí thực tế trên hóa đơn AWS. Kết quả có thể thay đổi theo mức sử dụng tài nguyên và giá dịch vụ tại thời điểm chạy.

### 6.2. Chi phí ước tính cho Processing Job K4

K4 sử dụng thời gian hoàn thành Processing Job trung bình để ước tính chi phí cho một lần chạy job.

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
- Mặc dù ARM mất nhiều thời gian hơn một chút, mức giá EC2 theo giờ thấp hơn giúp chi phí trên mỗi job vẫn thấp hơn.

Đây là ước tính dựa trên giá On-Demand và chi phí một volume EBS 20 GiB cho mỗi máy benchmark. Chưa bao gồm máy LoadGen, S3, ECR, IPv4, data transfer và thuế. Phí CPU surplus không được cộng vào ước tính; CloudWatch không ghi nhận khoản charged trong khoảng thời gian H12 đã kiểm tra.

Kết quả không phải hóa đơn AWS thực tế.

## 7. Minh chứng

- `evidence/week1/2026-12-11_pricing-t3-t4g.png` – giá t3.small và t4g.small hiển thị trong Learner Lab.
