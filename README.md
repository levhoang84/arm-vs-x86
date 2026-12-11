# arm-vs-x86: So sánh x86 (t3.small) và ARM Graviton (t4g.small) trên AWS

Môn: Cloud Computing (Đợt 2, HK1 2026-2027) · GVHD: Huỳnh Xuân Phụng
Nhóm: Hoàng (SV1: Hạ tầng và Mạng), Việt (SV2: Ứng dụng và Kiến trúc)

## Giới thiệu
Đề tài so sánh hiệu năng và chi phí giữa EC2 **t3.small (x86_64)** và **t4g.small (ARM64, Graviton2)** khi chạy cùng một ứng dụng container đa kiến trúc (Web API + Processing Job nặng CPU) trên AWS Learner Lab, region `us-east-1`. Kết quả 4 tuần là **Phase 1**; các đề tài sau (ECS/EKS đa kiến trúc, Lambda arm64, Graviton RDS) tái sử dụng mã nguồn và IaC ở đây.

## Kiến trúc
![architecture](docs/architecture.png)

Luồng chính: Dev build image đa kiến trúc -> push lên **Amazon ECR** -> hai EC2 (x86 và ARM, cùng subnet/AZ, EBS gp3 20 GB, gắn `LabInstanceProfile`) pull image và chạy -> metric gửi **CloudWatch**, kết quả lưu **S3**.

## Cấu trúc thư mục
```
arm-vs-x86/
├── app/        # Flask API (app.py), job (job.py), compute.py, Dockerfile, requirements.txt
├── docs/       # kiến trúc, thiết kế, kế hoạch benchmark, ghi chú, worklog
├── infra/      # setup.sh (dựng nền tảng), verify-cli.sh (kiểm tra credentials)
└── evidence/   # ảnh minh chứng, đặt tên YYYY-MM-DD_mo-ta.png
```

## Tài liệu
- Thiết kế: [app-design](docs/app-design.md), [compatibility-plan](docs/compatibility-plan.md), [benchmark-plan](docs/benchmark-plan.md)
- Ghi chú: [notes-container](docs/notes-container.md), [notes-infrastructure](docs/notes-infrastructure.md), [pricing](docs/pricing.md) (Hoàng)
- Cấu hình AWS: [network-config](docs/network-config.md), [iam-config](docs/iam-config.md) (Hoàng)
- [Worklog Tuần 1](docs/worklog-week1.md)

## Chạy thử cục bộ
```bash
cd app
docker build -t arm-vs-x86-app:local .
docker run --rm -p 8080:8080 arm-vs-x86-app:local
curl localhost:8080/health
curl "localhost:8080/hash?n=100000"
docker run --rm arm-vs-x86-app:local python job.py --rounds 2
```

## Build và push đa kiến trúc (Tuần 2)
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
docker buildx build --platform linux/amd64,linux/arm64 -t <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1 --push ./app
docker buildx imagetools inspect <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1
```

## Quy ước
- Region `us-east-1`; mọi tài nguyên đặt tên `arm-vs-x86-*`, gắn tag `Project=arm-vs-x86`, `Owner=Hoang|Viet`.
- Không commit credentials, file `.pem/.ppk`. Không tạo IAM user/role mới (dùng `LabRole`/`LabInstanceProfile`).
- Tắt/xoá tài nguyên tính phí sau mỗi phiên.
