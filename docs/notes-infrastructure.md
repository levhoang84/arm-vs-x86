# Ghi chú hạ tầng – EC2, Graviton, CPU Credits và CloudWatch

- **Dự án:** `arm-vs-x86`
- **Region:** `us-east-1` (US East – N. Virginia)
- **Ngày cập nhật:** 2026-12-18
- **Mục đích:** chuẩn bị kiến thức và quy tắc triển khai để so sánh EC2 x86_64 với ARM64 Graviton trong Tuần 2–3.

## Snapshot cấu hình triển khai Tuần 2 (theo ảnh minh chứng 2026-12-18)

| Thuộc tính                      | x86                      | ARM                     |
| ------------------------------- | ------------------------ | ----------------------- |
| Instance name                   | `bench-x86`              | `bench-arm`             |
| Instance ID                     | `i-093034d1f131e60e3`    | `i-0e185a40438c39ac6`   |
| Instance type                   | `t3.small`               | `t4g.small`             |
| Runtime architecture            | `x86_64`                 | `aarch64`               |
| AMI được chọn trong ảnh launch  | `ami-00f520ee0512d18fc`  | `ami-0b9649a2b81396507` |
| AMI family                      | Amazon Linux 2023 x86_64 | Amazon Linux 2023 arm64 |
| Availability Zone trên EC2 list | `us-east-1a`             | `us-east-1a`            |
| EBS trong ảnh cấu hình          | 1 volume, 20 GiB         | 1 volume, 20 GiB        |

Ảnh EC2 list ghi nhận hai instance Running và 3/3 status checks passed tại thời điểm chụp. Đây là ảnh chụp tại thời điểm đó, không khẳng định trạng thái hiện tại.

Ảnh launch cho thấy subnet `subnet-0a74ebb2af6972fa4` được chọn ở màn hình cấu hình x86. Chưa dùng ảnh này để kết luận subnet thực tế của cả hai instance; cần kiểm tra `describe-instances`. Loại volume EBS (gp3/gp2) và instance profile đang gắn cũng cần xác nhận bằng CLI/Console. Không suy ra các thông tin chưa thấy từ kích thước volume.

Ảnh minh chứng: `evidence/week2/ami-x86.png`, `ami-arm64.png`, `evidence/week2/ec2-instance.png`.

## 1. So sánh kiến trúc x86_64 và ARM64

### x86_64

- Kiến trúc bộ xử lý 64-bit thuộc hệ sinh thái x86, thường được dùng trên máy chủ Intel/AMD.
- Trong đề tài, đại diện là EC2 `t3.small`.
- Khi chạy container, image phải có manifest/image tương thích `linux/amd64`.

### ARM64 và AWS Graviton

- ARM64 là kiến trúc tập lệnh 64-bit của họ ARM.
- AWS Graviton là bộ xử lý do AWS thiết kế dựa trên kiến trúc Arm.
- Trong đề tài, đại diện là EC2 `t4g.small`, sử dụng Graviton2.
- Khi chạy container, image phải có biến thể tương thích `linux/arm64`.

### Thông số đối chiếu

| Thuộc tính               | `t3.small`        | `t4g.small`                |
| ------------------------ | ----------------- | -------------------------- |
| Kiến trúc                | x86_64            | ARM64                      |
| CPU                      | 2 vCPU            | 2 vCPU                     |
| RAM                      | 2 GiB             | 2 GiB                      |
| Họ instance              | T3 burstable      | T4g burstable              |
| CPU baseline             | 20% mỗi vCPU      | 20% mỗi vCPU               |
| CPU credits kiếm được    | 24 credits/giờ    | 24 credits/giờ             |
| Vai trò trong thí nghiệm | Máy x86 đối chứng | Máy ARM/Graviton đối chiếu |

Hai instance có cùng vCPU và RAM nhưng khác kiến trúc CPU và nền tảng phần cứng. Vì vậy, kết quả benchmark cần đo cả thời gian xử lý, thông lượng, độ ổn định và mức sử dụng tài nguyên; không kết luận chỉ từ giá hoặc một lần chạy.

## 2. Burstable performance và CPU Credits

T3 và T4g thuộc nhóm EC2 burstable. Cơ chế này cho phép instance hoạt động ở mức CPU baseline trong thời gian dài và dùng CPU credit để tăng hiệu năng khi workload cần CPU vượt baseline.

- Một CPU credit tương đương một vCPU chạy ở mức 100% trong một phút.
- `t3.small` và `t4g.small` có baseline 20% trên mỗi vCPU và kiếm được 24 CPU credits mỗi giờ.
- Khi workload dùng CPU thấp hơn baseline, instance tích lũy credit; khi burst vượt baseline, instance tiêu thụ credit.
- Nếu chạy workload CPU cao liên tục, số dư credit có thể giảm. Khi hết credit, hiệu năng ở chế độ Standard có thể bị giới hạn quanh baseline.
- Chế độ Unlimited có thể cho phép vượt baseline lâu hơn nhưng có thể phát sinh phí surplus CPU credits.

### Cách kiểm soát trong benchmark

1. Ghi lại chế độ credit (Standard/Unlimited) của cả hai instance.
2. Dùng cùng chế độ cho hai máy.
3. Theo dõi `CPUCreditBalance` trước, trong và sau mỗi lần chạy.
4. Để instance nghỉ và phục hồi credit giữa các lần chạy nếu cần.
5. Ghi nhận mọi khoản CPU surplus credit nếu bật Unlimited.
6. Không chạy benchmark chỉ một lần; lặp lại và báo cáo trung bình cùng độ lệch chuẩn.

## 3. Amazon EBS – gp3

- EBS là block storage gắn với EC2, thường dùng làm root volume hoặc volume dữ liệu.
- Dự án dự kiến dùng cùng loại volume `gp3`, cùng dung lượng 20 GiB cho mỗi EC2.
- gp3 có baseline mặc định 3.000 IOPS và 125 MB/s throughput mà không cần mua thêm hiệu năng vượt baseline.
- Dung lượng, IOPS và throughput bổ sung (nếu cấu hình vượt mức đi kèm) có thể phát sinh chi phí riêng.
- Để so sánh công bằng, hai EC2 phải dùng cùng dung lượng, loại volume và cấu hình IOPS/throughput.

## 4. Amazon ECR và Docker multi-architecture

Amazon ECR là registry lưu trữ container image. Repository của dự án:

- Repository: `arm-vs-x86-app`
- Region: `us-east-1`
- URI: `189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app`

Một Docker image thông thường có thể chỉ chạy trên một kiến trúc. Để cùng một image tag hoạt động trên x86 và ARM, cần publish manifest list/image index chứa các image manifest tương ứng.

- `linux/amd64`: biến thể cho EC2 x86_64 (`t3.small`).
- `linux/arm64`: biến thể cho EC2 ARM64 (`t4g.small`).
- Docker Buildx hỗ trợ build và publish nhiều platform trong một lần build.
- QEMU có thể hỗ trợ giả lập kiến trúc khi build trên máy không cùng kiến trúc, nhưng có thể chậm hơn build native.
- Khi kiểm tra image đã push, dùng `docker buildx imagetools inspect <image-uri>:<tag>` và xác nhận cả hai platform.

Lỗi `exec format error` thường xuất hiện khi container cố chạy binary không phù hợp kiến trúc CPU. Cần kiểm tra platform image, binary native, base image và các dependency có thành phần biên dịch.

## 5. Amazon CloudWatch

CloudWatch thu thập và hiển thị metrics/logs để theo dõi EC2.

### Metrics EC2 cơ bản

Các metric EC2 cơ bản có thể xem trong namespace `AWS/EC2`:

| Metric              | Ý nghĩa                                       |
| ------------------- | --------------------------------------------- |
| `CPUUtilization`    | Phần trăm CPU đang sử dụng                    |
| `NetworkIn`         | Số byte nhận qua mạng                         |
| `NetworkOut`        | Số byte gửi qua mạng                          |
| `StatusCheckFailed` | Kết quả kiểm tra trạng thái instance          |
| `CPUCreditBalance`  | Số CPU credit còn lại của instance burstable  |
| `CPUCreditUsage`    | CPU credit đã tiêu thụ trong khoảng thời gian |

Tần suất metric phụ thuộc chế độ monitoring. Basic monitoring thường cung cấp dữ liệu theo chu kỳ 5 phút; detailed monitoring cung cấp chu kỳ 1 phút và có thể phát sinh phí.

### RAM và CloudWatch Agent

EC2 không tự cung cấp metric RAM ở cấp hệ điều hành trong bộ metric mặc định. Muốn theo dõi memory utilization, cần cài và cấu hình CloudWatch Agent trên máy EC2, sau đó gửi metric tùy chỉnh (ví dụ `mem_used_percent`) lên CloudWatch.

Cần kiểm tra quyền IAM của instance profile, cấu hình agent, namespace, dimension và chu kỳ thu thập trước khi benchmark.

### Metric nên ghi trong dự án

- CPUUtilization
- NetworkIn / NetworkOut
- StatusCheckFailed
- CPUCreditBalance / CPUCreditUsage
- RAM utilization (`mem_used_percent`) nếu đã cài CloudWatch Agent

## 6. Nguyên tắc so sánh công bằng

Hai instance cần được cấu hình càng giống nhau càng tốt, ngoại trừ kiến trúc CPU:

- Cùng Region, cùng Availability Zone và cùng subnet nếu khả dụng.
- Cùng hệ điều hành Amazon Linux 2023 nhưng chọn AMI đúng kiến trúc: x86_64 cho t3 và arm64 cho t4g.
- Cùng dung lượng EBS gp3 20 GiB và cùng cấu hình hiệu năng volume.
- Cùng phiên bản ứng dụng, thư viện, Docker image tag và dữ liệu đầu vào.
- Cùng Security Group, cách truy cập và điều kiện mạng.
- Cùng chế độ CPU credit và quy trình warm-up/ nghỉ giữa các lần đo.
- Ghi lại thời gian chạy, request/second, latency, CPU, RAM và CPU credit.

## 7. Vì sao chưa có `infra/launch.sh` và `credit-spec.json`

Hai EC2 đã được tạo thủ công trong AWS Console và đang có ID cụ thể được ghi trong tài liệu. Repository hiện giữ `infra/setup.sh` cho các thao tác kiểm tra/xác minh an toàn. Không thêm script launch tự động khi chưa có đầy đủ tham số đã xác minh (AMI, subnet, profile, volume, tags, user data), vì chạy lại có thể tạo EC2 trùng và phát sinh chi phí.

Tương tự, không thêm `credit-spec.json` với giá trị `standard` hoặc `unlimited` khi chưa có output xác nhận chế độ CPU Credit đang gắn trên từng instance. Trước benchmark, lấy cấu hình thực tế bằng:

```bash
aws ec2 describe-instance-credit-specifications \
  --region us-east-1 \
  --instance-ids i-093034d1f131e60e3 i-0e185a40438c39ac6
```

Chỉ tạo file cấu hình/automation sau khi nhóm thống nhất chế độ credit cần dùng và đã xác minh quyền Learner Lab.
