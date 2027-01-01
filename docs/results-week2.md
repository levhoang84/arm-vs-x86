# Kết quả triển khai và kiểm thử – Tuần 2

- **Dự án:** `arm-vs-x86`
- **Region:** `us-east-1`
- **Ngày bộ ảnh minh chứng:** `2026-12-18`
- **Môi trường:** AWS Academy Learner Lab

## 1. Tóm tắt trạng thái

Tuần 2 đã triển khai ứng dụng container trên hai EC2, xác nhận hai platform image, kiểm thử ba endpoint và lưu ảnh CloudWatch. Các mục chưa có bằng chứng được giữ ở trạng thái cần thực hiện/xác nhận.

| Hạng mục                          | Trạng thái              | Bằng chứng/ghi chú                                                                      |
| --------------------------------- | ----------------------- | --------------------------------------------------------------------------------------- |
| EC2 x86 `t3.small`                | Đã triển khai           | Instance `i-093034d1f131e60e3`                                                          |
| EC2 ARM `t4g.small`               | Đã triển khai           | Instance `i-0e185a40438c39ac6`                                                          |
| Cùng Availability Zone            | Đã xác nhận qua ảnh EC2 | Cả hai hiển thị `us-east-1a`                                                            |
| AMI x86/ARM                       | Có ảnh lựa chọn AMI     | ID và chi tiết tại Mục 2; ảnh cấu hình launch, không thay thế output describe-instances |
| EBS dung lượng                    | Có ảnh cấu hình         | Mỗi máy hiển thị 1 volume 20 GiB; loại volume cần xác nhận riêng                        |
| Docker cài đặt                    | Có ảnh                  | t3 và t4g                                                                               |
| ECR image tag `v1`                | Đã push                 | Repository `arm-vs-x86-app`                                                             |
| Multi-arch manifest               | Đã xác nhận             | `linux/amd64` và `linux/arm64` trong ảnh inspect                                        |
| API `/health`, `/hash`, `/matrix` | Đạt                     | HTTP 200; digest/checksum tương ứng giống nhau                                          |
| CloudWatch metrics                | Đã lưu ảnh              | CPU, credit, network, status check                                                      |
| Processing Job `job.py`           | Chưa xác nhận           | Chưa có output chạy trên cả hai EC2                                                     |
| Upload S3 prefix `week2/`         | Chưa xác nhận           | Cần output `aws s3 ls --recursive`                                                      |
| Benchmark chính thức              | Chưa thực hiện          | Theo kế hoạch Tuần 3                                                                    |

## 2. Hai môi trường EC2

| Thuộc tính                | x86                      | ARM                     |
| ------------------------- | ------------------------ | ----------------------- |
| Name                      | `bench-x86`              | `bench-arm`             |
| Instance type             | `t3.small`               | `t4g.small`             |
| Instance ID               | `i-093034d1f131e60e3`    | `i-0e185a40438c39ac6`   |
| Private IP                | `172.31.38.242`          | `172.31.40.168`         |
| Runtime architecture      | `x86_64`                 | `aarch64`               |
| Docker platform           | `linux/amd64`            | `linux/arm64`           |
| Availability Zone         | `us-east-1a`             | `us-east-1a`            |
| AMI ID trong ảnh cấu hình | `ami-00f520ee0512d18fc`  | `ami-0b9649a2b81396507` |
| AMI family                | Amazon Linux 2023 x86_64 | Amazon Linux 2023 arm64 |
| EBS trong ảnh cấu hình    | 1 volume, 20 GiB         | 1 volume, 20 GiB        |

Ảnh EC2 list ghi nhận hai instance Running và 3/3 checks passed tại thời điểm chụp. Trạng thái này có thể thay đổi sau khi Stop/Start.

Ảnh AMI là ảnh lựa chọn cấu hình lúc launch. Để có hồ sơ cấu hình cuối cùng đầy đủ, nên chạy `describe-instances` và `describe-volumes` để xác nhận AMI, subnet, profile, volume type và tags của instance đang tồn tại.

## 3. Docker và ECR multi-architecture

- ECR repository: `arm-vs-x86-app`
- Image tag: `v1`
- Image URI:

```text
189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1
```

Ảnh `evidence/week2/ecr-image-manifest.png` ghi nhận kết quả `docker buildx imagetools inspect` với image index chứa:

- `linux/amd64`
- `linux/arm64`

Ảnh `evidence/week2/buildx-multiarch-push.png` ghi nhận quá trình build và push multi-platform image. Vì vậy, mục manifest không còn là hạng mục thiếu.

## 4. Kiểm thử ứng dụng

### 4.1. Health endpoint

- x86: HTTP 200, `machine=x86_64`, Python `3.12.16`, `status=ok`.
- ARM: HTTP 200, `machine=aarch64`, Python `3.12.16`, `status=ok`.

### 4.2. Hash endpoint

Request: `/hash?n=200000`

Hai máy trả cùng digest:

```text
9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2
```

Thời gian lần gọi được ghi nhận:

- t3.small: `161.351 ms`
- t4g.small: `162.961 ms`

### 4.3. Matrix endpoint

Request: `/matrix?size=120`

Hai máy trả cùng checksum:

```text
e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549
```

Thời gian lần gọi được ghi nhận:

- t3.small: `118.939 ms`
- t4g.small: `109.748 ms`

Các thời gian trên là kết quả của lần gọi kiểm tra đơn lẻ, không có warm-up và nhiều lần lặp theo quy trình benchmark. Không dùng chúng để kết luận hiệu năng x86/ARM.

## 5. CloudWatch

Đã lưu ảnh biểu đồ riêng theo metric, gồm cả hai instance:

| Metric              | Ảnh minh chứng                                 | Nhận xét                                        |
| ------------------- | ---------------------------------------------- | ----------------------------------------------- |
| `CPUUtilization`    | `evidence/week2/cpu-comparison.png`    | Đã hiển thị hai instance                        |
| `CPUCreditUsage`    | `evidence/week2/cpu-credit-usage.png`   | Đã hiển thị hai instance                        |
| `CPUCreditBalance`  | `evidence/week2/cpu-credit-balance.png` | Đã hiển thị hai instance                        |
| `NetworkIn`         | `evidence/week2/network-in.png`         | Đã hiển thị hai instance                        |
| `NetworkOut`        | `evidence/week2/network-out.png`        | Đã hiển thị hai instance                        |
| `StatusCheckFailed` | `evidence/week2/status-check.png`       | Hai đường biểu đồ ở mức 0 trong cửa sổ quan sát |

Các ảnh được chụp với khoảng thời gian hiển thị 3 giờ. Chúng chứng minh đã xem metric trong cửa sổ đó; không phải dữ liệu benchmark và không đại diện cho toàn bộ thời gian hoạt động của instance.

Chế độ CPU Credit Standard/Unlimited chưa được xác nhận bằng output CLI trong bộ minh chứng. Trước benchmark Tuần 3, cần kiểm tra cấu hình của cả hai máy và chọn cùng chế độ.

## 6. Các hạng mục còn mở

1. Chạy `job.py` trên cả hai EC2 với cùng tham số, lưu JSON output và đối chiếu digest/checksum.
2. Xác nhận bằng CLI cấu hình cuối cùng: AMI, subnet, AZ, instance profile, EBS volume type/size, tags.
3. Xác nhận chế độ CPU Credit của hai instance.
4. Upload `results/` và `evidence/week2/` lên bucket S3 hiện có, sau đó lưu output liệt kê object.
5. Kiểm tra `docker logs`, giới hạn CPU/RAM và hành vi tự khởi động lại nếu các nội dung này nằm trong checklist nộp bài.
6. Thực hiện benchmark chính thức ở Tuần 3 theo `docs/benchmark-plan.md`.

## 7. Kết luận

Trong phạm vi có bằng chứng, nhóm đã triển khai cùng ứng dụng container trên EC2 x86 và ARM, xác nhận image index có hai platform, kiểm thử API thành công và thu thập các metric CloudWatch cơ bản. Hai phép tính `/hash` và `/matrix` cho kết quả giống nhau trên hai kiến trúc. Chưa có cơ sở để kết luận máy nào nhanh hơn hoặc tiết kiệm chi phí hơn; phần đó cần benchmark có kiểm soát ở Tuần 3.

## 8. Danh sách ảnh minh chứng

- AMI/EC2/Security Group: `ami-x86.png`, `ami-arm64.png`, `evidence/week2/ec2-instance.png`, `security-group.png`.
- Docker/ECR: `t3-docker-installed.png`, `t4g-docker-installed.png`, `buildx-multiarch-push.png`, `ecr-repository.png`, `evidence/week2/ecr-image-manifest.png`.
- API: `t3-container-health.png`, `t4g-container-health.png`, `t3-compute-api.png`, `t4g-compute-api.png`.
- CloudWatch: `evidence/week2/cpu-comparison.png`, `evidence/week2/cpu-credit-usage.png`, `evidence/week2/cpu-credit-balance.png`, `evidence/week2/network-in.png`, `evidence/week2/network-out.png`, `evidence/week2/status-check.png`.
