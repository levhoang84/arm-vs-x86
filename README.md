# arm-vs-x86: So sánh x86 (t3.small) và ARM Graviton (t4g.small) trên AWS

**Môn:** Cloud Computing (Đợt 2, HK1 2026–2027) · **GVHD:** TS. Huỳnh Xuân Phụng  
**Nhóm:** Lê Văn Hoàng (hạ tầng/mạng) và Võ Đỗ Hoàng Việt (ứng dụng/container)  
**Region:** `us-east-1` · **Môi trường:** AWS Academy Learner Lab

## 1. Mục tiêu

So sánh khả năng tương thích, hiệu năng và chi phí khi chạy cùng ứng dụng Web API và Processing Job trên EC2 `t3.small` (x86_64) và `t4g.small` (ARM64/Graviton2). Tuần 2 đã hoàn thành triển khai và kiểm thử chức năng cơ bản; benchmark định lượng được lên kế hoạch cho Tuần 3.

## 2. Kiến trúc

![Sơ đồ kiến trúc](docs/image/architecture.png)

Luồng triển khai: mã nguồn → Docker Buildx multi-platform → Amazon ECR → hai EC2 pull cùng tag image → Web API/Processing Job → CloudWatch theo dõi metrics. S3 được dùng để lưu kết quả và minh chứng sau khi upload và xác minh quyền truy cập.

## 3. Cấu trúc repository

```text
arm-vs-x86/
├── app/                         # Flask API, compute workload, Processing Job, Dockerfile
├── benchmark/                   # Công cụ benchmark (dùng ở Tuần 3)
├── docs/
│   ├── Worklog.md               # Nhật ký theo phiên; giờ thực tế do thành viên xác nhận
│   ├── benchmark-plan.md
│   ├── compatibility-issues.md
│   ├── notes-infrastructure.md
│   └── results-week2.md
├── infra/
│   └── setup.sh                 # Kiểm tra/xác minh hạ tầng; không tự xóa tài nguyên
├── report/                      # Báo cáo tuần
└── evidence/
    ├── week1/                   # Minh chứng hạ tầng tuần 1
    └── week2/                   # Minh chứng triển khai/API/CloudWatch tuần 2
```

## 4. Tài liệu

- Thiết kế ứng dụng: [docs/app-design.md](docs/app-design.md)
- Kế hoạch tương thích: [docs/compatibility-plan.md](docs/compatibility-plan.md)
- Kết quả tương thích: [docs/compatibility-issues.md](docs/compatibility-issues.md)
- Kế hoạch benchmark: [docs/benchmark-plan.md](docs/benchmark-plan.md)
- Ghi chú container: [docs/notes-container.md](docs/notes-container.md)
- Ghi chú hạ tầng: [docs/notes-infrastructure.md](docs/notes-infrastructure.md)
- Cấu hình mạng/IAM: [docs/network-config.md](docs/network-config.md), [docs/iam-config.md](docs/iam-config.md)
- Giá tham khảo: [docs/pricing.md](docs/pricing.md)
- Kết quả Tuần 2: [docs/results-week2.md](docs/results-week2.md)
- Worklog: [docs/Worklog.md](docs/Worklog.md)
- Báo cáo: [report/bao-cao-tuan-1.md](report/bao-cao-tuan-1.md), [report/bao-cao-tuan-2.md](report/bao-cao-tuan-2.md)

## 5. Môi trường đã triển khai

| Thuộc tính         | x86                   | ARM                   |
| ------------------ | --------------------- | --------------------- |
| Instance           | `t3.small`            | `t4g.small`           |
| Instance ID        | `i-093034d1f131e60e3` | `i-0e185a40438c39ac6` |
| Private IP         | `172.31.38.242`       | `172.31.40.168`       |
| Runtime            | `x86_64`              | `aarch64`             |
| Container platform | `linux/amd64`         | `linux/arm64`         |
| Availability Zone  | `us-east-1a`          | `us-east-1a`          |

Cả hai instance dùng cùng ECR repository `arm-vs-x86-app`, tag `v1`. Ảnh manifest đã ghi nhận hai platform `linux/amd64` và `linux/arm64`. Ảnh danh sách EC2 ghi nhận hai máy ở trạng thái Running và 3/3 checks passed tại thời điểm chụp; đây không phải trạng thái hiện tại theo thời gian thực.

## 6. Kết quả kiểm thử Tuần 2

- `/health`: HTTP 200 trên cả hai kiến trúc.
- `/hash?n=200000`: digest giống nhau.
- `/matrix?size=120`: checksum giống nhau.
- CloudWatch: đã lưu ảnh CPUUtilization, CPUCreditUsage, CPUCreditBalance, NetworkIn, NetworkOut và StatusCheckFailed; biểu đồ StatusCheckFailed hiển thị 0 trong khoảng quan sát 3 giờ.
- Thời gian API đơn lẻ chỉ là dữ liệu kiểm tra chức năng, không dùng kết luận máy nào nhanh hơn.

Processing Job, benchmark chính thức, upload S3 được xác minh và tổng hợp giờ Worklog vẫn là các mục cần hoàn tất/xác nhận. Xem [docs/results-week2.md](docs/results-week2.md).

## 7. Bảo mật và vận hành

- Không commit credentials, access key, secret key, session token, private key hoặc file `.pem/.ppk`.
- Không mở SSH/API ra `0.0.0.0/0`.
- Không tạo lại bucket S3 nếu bucket hiện có chỉ bị lỗi quyền/Region; kiểm tra nguyên nhân trước.
- Không terminate EC2 hoặc xóa EBS khi chưa thống nhất và chưa sao lưu dữ liệu.
- Stop EC2 khi không cần sử dụng; lưu ý EBS và một số tài nguyên khác vẫn có thể phát sinh chi phí.
- Script `infra/setup.sh` dùng để kiểm tra/xác minh; S3 và ECR không tự tạo tài nguyên thay thế khi không truy cập được. Chưa thêm script launch EC2 tự động vì máy hiện tại đã được tạo và cần tránh tạo trùng.
