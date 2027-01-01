# Cấu hình IAM (Tuần 1)

- **Ngày kiểm tra:** 2026-12-10
- **Account ID:** `189674884472`
- **Region triển khai:** `us-east-1`
- **Môi trường:** AWS Academy Learner Lab
- **Quy định:** sử dụng `LabRole` và `LabInstanceProfile` được cung cấp; không tạo IAM User/Role mới.
- **Bảo mật:** tuyệt đối không commit Access Key, Secret Access Key, Session Token hoặc credentials vào Git.

## 1. Danh tính phiên CloudShell

Lệnh `aws sts get-caller-identity` trả về Account ID `189674884472`. ARN phiên CLI có dạng assumed role `voclabs`, là danh tính phiên Learner Lab dùng trong CloudShell.

Danh tính CLI `voclabs` và instance role `LabRole` là hai mục đích khác nhau:

- `voclabs`: credentials tạm thời của phiên Learner Lab dùng để thao tác AWS CLI.
- `LabRole`: role dự kiến gắn vào EC2 thông qua instance profile khi triển khai ở Tuần 2.

## 2. Role và Instance Profile

| Thành phần             | Giá trị                                  |
| ---------------------- | ---------------------------------------- |
| IAM Role               | `LabRole`                                |
| Role ARN               | `arn:aws:iam::189674884472:role/LabRole` |
| Instance Profile       | `LabInstanceProfile`                     |
| Role nằm trong profile | `LabRole`                                |

**Kế hoạch Tuần 2:** khi launch EC2, gắn instance profile `LabInstanceProfile` để ứng dụng trên EC2 nhận quyền từ `LabRole`. Không đưa credentials tĩnh vào AMI, Docker image hoặc source code.

## 3. Các thao tác đã kiểm tra

| Thao tác                                                              | Kết quả        | Ghi chú                                                |
| --------------------------------------------------------------------- | -------------- | ------------------------------------------------------ |
| `sts get-caller-identity`                                             | Thành công     | Xác nhận Account ID và phiên Learner Lab               |
| `iam get-role --role-name LabRole`                                    | Thành công     | Đọc thông tin LabRole                                  |
| `iam get-instance-profile --instance-profile-name LabInstanceProfile` | Thành công     | Profile chứa LabRole                                   |
| EC2 describe VPC/Subnet/Route Table/IGW                               | Thành công     | Các thao tác chỉ đọc                                   |
| Tạo Security Group và ingress rules                                   | Thành công     | Đã tạo `arm-vs-x86-sg`                                 |
| S3 create bucket và cấu hình Block Public Access                      | Thành công     | Bucket `arm-vs-x86-hoang-189674884472`                 |
| S3 upload/list/read/delete file mẫu                                   | Thành công     | File kiểm tra đã được xóa; bucket không còn file mẫu   |
| ECR create repository                                                 | Thành công     | Repository `arm-vs-x86-app`                            |
| ECR get-login-password                                                | Thành công     | Lệnh trả về `ECR token OK`; không in token ra màn hình |
| CloudWatch metrics EC2                                                | Chưa thực hiện | Thực hiện sau khi có EC2 ở Tuần 2                      |

## 4. Dịch vụ và mục đích sử dụng

| Dịch vụ    | Mục đích trong dự án                                                       |
| ---------- | -------------------------------------------------------------------------- |
| EC2        | Chạy cặp máy `t3.small` x86_64 và `t4g.small` ARM64                        |
| ECR        | Lưu trữ Docker image đa kiến trúc và phân phối image cho EC2               |
| S3         | Lưu dữ liệu đầu vào, kết quả benchmark và tài liệu nếu cần                 |
| CloudWatch | Theo dõi CPU, network, trạng thái instance và RAM khi cài CloudWatch Agent |

Quyền thực tế còn phụ thuộc policy do Learner Lab cấp. Nếu gặp `AccessDenied`, ghi lại lệnh và thông báo lỗi, sau đó báo giảng viên/quản trị Lab; không tự tạo role hoặc sửa policy.

## 5. Lệnh kiểm tra lại

```bash
aws sts get-caller-identity

aws iam get-role \
  --role-name LabRole \
  --query 'Role.{Name:RoleName,Arn:Arn}'

aws iam get-instance-profile \
  --instance-profile-name LabInstanceProfile \
  --query 'InstanceProfile.{Name:InstanceProfileName,Roles:Roles[].RoleName}'

aws s3api get-public-access-block \
  --bucket arm-vs-x86-hoang-189674884472

aws ecr describe-repositories \
  --repository-names arm-vs-x86-app \
  --region us-east-1
```

## 6. Bằng chứng

- `evidence/week1/2026-12-10_sts-identity.png`
- `evidence/week1/2026-12-10_iam-check.png`
- `evidence/week1/2026-12-11_s3-create.png`
- `evidence/week1/2026-12-11_ecr-repo.png`
