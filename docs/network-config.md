# Cấu hình mạng (Tuần 1)

- **Ngày kiểm tra:** 2026-12-10
- **Account ID:** `189674884472`
- **Region:** `us-east-1` (US East – N. Virginia)
- **Công cụ:** AWS CloudShell trong AWS Academy Learner Lab (phiên CLI dùng role `voclabs`)
- **Nguyên tắc:** sử dụng Default VPC có sẵn; không thay đổi các tài nguyên mạng dùng chung.

## 1. Default VPC

| Thành phần | Giá trị |
|---|---|
| VPC ID | `vpc-05775a3e7f2a22950` |
| IPv4 CIDR | `172.31.0.0/16` |
| Internet Gateway | `igw-01f72b3382c87230b` |
| Route Table ID | Chưa ghi nhận ID trong log; xem lệnh truy vấn bên dưới |

Lấy Route Table ID:

```bash
aws ec2 describe-route-tables \
  --filters Name=vpc-id,Values=vpc-05775a3e7f2a22950 \
  --query 'RouteTables[].RouteTableId' \
  --output table
```

## 2. Route table

Các route đã kiểm tra:

| Destination | Target | Ý nghĩa |
|---|---|---|
| `172.31.0.0/16` | `local` | Giao tiếp nội bộ trong VPC |
| `0.0.0.0/0` | `igw-01f72b3382c87230b` | Route mặc định ra Internet |

## 3. Subnet và Availability Zone

Tất cả sáu subnet được kiểm tra đều có `MapPublicIpOnLaunch=True`.

| AZ | Subnet ID | CIDR | MapPublicIpOnLaunch |
|---|---|---|---|
| `us-east-1a` | `subnet-0a74ebb2af6972fa4` | `172.31.32.0/20` | `True` |
| `us-east-1b` | `subnet-0c8db267c1307d206` | `172.31.0.0/20` | `True` |
| `us-east-1c` | `subnet-0fc72e520eeaee463` | `172.31.80.0/20` | `True` |
| `us-east-1d` | `subnet-075e1cc52fcae5dd6` | `172.31.16.0/20` | `True` |
| `us-east-1e` | `subnet-0fdc19f9a674f572c` | `172.31.48.0/20` | `True` |
| `us-east-1f` | `subnet-0066eb5a2fdb3cd43` | `172.31.64.0/20` | `True` |

`MapPublicIpOnLaunch=True` có nghĩa subnet được cấu hình tự động gán public IPv4 cho instance khi launch nếu tùy chọn public IP không bị tắt ở cấu hình instance/network interface. Việc truy cập Internet còn phụ thuộc route table, security group, network ACL và cấu hình instance.

## 4. Lựa chọn subnet cho Tuần 2

- **AZ dự kiến:** `us-east-1a`.
- **Subnet:** `subnet-0a74ebb2af6972fa4`.
- **Kế hoạch:** đặt `t3.small` (x86_64) và `t4g.small` (ARM64) trong cùng AZ/subnet để giảm khác biệt về điều kiện mạng.
- **Điều kiện trước khi launch:** kiểm tra cả hai instance type và AMI phù hợp đều khả dụng trong AZ đã chọn. Nếu không, chọn một AZ khác mà cả hai loại máy đều có thể chạy.

## 5. Security Group

| Thuộc tính | Giá trị |
|---|---|
| Name | `arm-vs-x86-sg` |
| Security Group ID | `sg-05d322b8d986b1a78` |
| VPC | `vpc-05775a3e7f2a22950` |
| Tags | `Project=arm-vs-x86`, `Owner=Hoang`, `Name=arm-vs-x86-sg` |

Inbound rules đã cấu hình:

| Port | Protocol | Source | Description |
|---|---|---|---|
| 22 | TCP | IP Hoàng dạng `/32` | `Hoang-ssh` |
| 8080 | TCP | IP Hoàng dạng `/32` | `Hoang-app` |
| 22 | TCP | IP Việt dạng `/32` | `Viet-ssh` |
| 8080 | TCP | IP Việt dạng `/32` | `Viet-app` |

Không mở `0.0.0.0/0`. Không ghi địa chỉ IP cá nhân vào repository. Khi IP thành viên thay đổi, cập nhật rule tương ứng và xóa rule cũ.

Kiểm tra rule:

```bash
aws ec2 describe-security-groups \
  --group-ids sg-05d322b8d986b1a78 \
  --query 'SecurityGroups[0].IpPermissions[].{Protocol:IpProtocol,From:FromPort,To:ToPort,CIDR:IpRanges[].CidrIp}' \
  --output table
```

## 6. Kết luận

Default VPC hiện có Internet Gateway, route mặc định `0.0.0.0/0` đến Internet Gateway và các subnet tự động gán public IPv4. Với mục tiêu của Tuần 1, có thể tái sử dụng VPC hiện tại, không cần tạo VPC mới.

## 7. Bằng chứng

- `evidence/week1/2026-12-10_network-check.png`
- `evidence/week1/2026-12-10_route-table.png`
- `evidence/week1/2026-12-11_sg-rules.png`
- `evidence/week1/2026-12-11_sg-console_inbound-rules.png`
