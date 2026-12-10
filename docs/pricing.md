# AWS Pricing – Dự án arm-vs-x86

- **Ngày tra cứu/ghi nhận:** 2026-12-11
- **Region:** `us-east-1` (US East – N. Virginia)
- **Đơn vị tiền tệ:** USD
- **Mô hình EC2:** Linux/Unix, Shared tenancy, On-Demand
- **Nguồn giá EC2 chính:** màn hình chọn Instance type trong AWS Academy Learner Lab của nhóm, chụp ngày 2026-12-11.

## 1. EC2 On-Demand – t3.small và t4g.small

Ảnh chụp màn hình Instance type trong Learner Lab hiển thị:

| Instance | Kiến trúc | vCPU | RAM | Linux On-Demand |
|---|---|---:|---:|---:|
| `t3.small` | x86_64 | 2 | 2 GiB | **$0.0208/giờ** |
| `t4g.small` | ARM64 (Graviton2) | 2 | 2 GiB | **$0.0168/giờ** |

Cả hai có cùng số vCPU và RAM. `t4g.small` có giá hiển thị thấp hơn trong ảnh Learner Lab.

### Ước tính theo 730 giờ/tháng

Công thức:

`Chi phí tháng = Giá mỗi giờ × Số giờ sử dụng`

| Instance | Tính toán | Chi phí ước tính |
|---|---:|---:|
| `t3.small` | 0.0208 × 730 | **$15.18/tháng** |
| `t4g.small` | 0.0168 × 730 | **$12.26/tháng** |

- Chênh lệch: `$0.0208 - $0.0168 = $0.0040/giờ`.
- Tiết kiệm theo tháng: khoảng `$2.92` nếu chạy liên tục 730 giờ.
- Tỷ lệ thấp hơn: `($0.0040 / $0.0208) × 100 ≈ 19.23%`.

Đây là so sánh giá instance, chưa bao gồm EBS, địa chỉ IPv4, truyền dữ liệu, CloudWatch, thuế hoặc phí CPU credit vượt mức.

## 2. EBS gp3

Dự kiến mỗi EC2 dùng một volume `gp3` dung lượng 20 GiB. Mức giá tham khảo của gp3 tại Region có giá $0.08/GB-tháng:

| Hạng mục | Công thức | Ước tính |
|---|---:|---:|
| Một volume 20 GiB | 20 × $0.08 | **$1.60/tháng** |
| Hai volume 20 GiB | 40 × $0.08 | **$3.20/tháng** |

Giá trên chỉ là dung lượng lưu trữ. gp3 bao gồm baseline 3.000 IOPS và 125 MB/s; IOPS/throughput provision thêm vượt mức đi kèm có thể tính phí riêng. EBS được tính theo thời gian provisioned, kể cả khi EC2 đã stop nhưng volume vẫn còn.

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

Nếu instance chạy ở chế độ Unlimited và tích lũy surplus CPU credits, AWS có thể tính phí credit vượt mức. Giá Linux được công bố:

| Họ instance | Phí surplus CPU credit |
|---|---:|
| T3 | $0.05/vCPU-hour |
| T4g | $0.04/vCPU-hour |

Không cộng khoản này vào ước tính cơ bản nếu chưa phát sinh surplus. Trong benchmark, theo dõi `CPUCreditBalance`/`CPUCreditUsage`, ghi chế độ credit và tránh để khác chế độ giữa hai máy.

## 6. Công thức Cost-per-request

Theo yêu cầu đề tài:

`Cost-per-request = Chi phí instance mỗi giờ / Số request xử lý được mỗi giờ`

Nếu tính thêm EBS hoặc chi phí hạ tầng khác:

`Hourly infrastructure cost = EC2 hourly cost + (EBS monthly cost / hours in month) + other hourly-equivalent charges`

`Cost-per-request = Hourly infrastructure cost / Requests processed per hour`

## 7. Minh chứng

- `evidence/2026-12-11_pricing-t3-t4g.png` – giá t3.small và t4g.small hiển thị trong Learner Lab.

