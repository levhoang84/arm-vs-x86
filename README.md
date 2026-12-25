# arm-vs-x86: So sánh x86 và ARM Graviton trên AWS

So sánh khả năng tương thích, hiệu năng và chi phí khi chạy cùng một Web API và Processing Job trên EC2 `t3.small` (x86_64) và `t4g.small` (ARM64, Graviton2).

**Môn:** Cloud Computing (Đợt 2, HK1 2026–2027) · **GVHD:** TS. Huỳnh Xuân Phụng
**Nhóm:** Lê Văn Hoàng (hạ tầng, giám sát, chi phí) · Võ Đỗ Hoàng Việt (ứng dụng, container, benchmark)
**Region:** `us-east-1` · **Môi trường:** AWS Academy Learner Lab

## Kết quả chính

Mỗi kịch bản đo 5 lượt trên mỗi máy, không ghi nhận lỗi HTTP hay socket. Giá trị dưới đây là trung bình.

| Kịch bản                      |     x86 |     ARM | Nhận xét                            |
| ----------------------------- | ------: | ------: | ----------------------------------- |
| K1 `/health`, đo lại (req/s)  | 1.087,2 | 1.160,0 | CV 6,16% và 7,49%, chỉ để tham khảo |
| K2 `/hash?n=200000` (req/s)   |    6,14 |   13,26 | ARM bằng 2,16 lần x86               |
| K3 `/matrix?size=120` (req/s) |    9,70 |   16,10 | ARM bằng 1,66 lần x86               |
| K4 Processing Job (giây/job)  |   5,055 |   5,197 | x86 nhanh hơn khoảng 2,7%           |

Chi phí ước tính (EC2 On-Demand và một volume gp3 20 GiB, USD):

| Kịch bản                  |        x86 |        ARM |
| ------------------------- | ---------: | ---------: |
| K1 đo lại, mỗi 1M request |   0,005874 |   0,004548 |
| K2, mỗi 1M request        |   1,039994 |   0,397820 |
| K3, mỗi 1M request        |   0,658413 |   0,327630 |
| K4, mỗi job               | 0,00003228 | 0,00002742 |

Kết quả phụ thuộc vào loại tải và không cho thấy kiến trúc nào luôn nhanh hơn. Đợt K1 đầu tiên có CV cao (x86 20,91%, ARM 9,98%) nên được giữ riêng. Chi tiết: [benchmark-results.md](docs/benchmark-results.md) và [pricing.md](docs/pricing.md).

## Kiến trúc

![Sơ đồ kiến trúc](docs/image/architecture.png)

Mã nguồn → Docker Buildx multi-platform → Amazon ECR → hai EC2 pull cùng tag `v1` → máy phát tải `wrk` gửi request qua private IP → CloudWatch theo dõi → S3 lưu kết quả và minh chứng.

| Vai trò      | Instance    | Kiến trúc | Private IP      |
| ------------ | ----------- | --------- | --------------- |
| Máy đích x86 | `t3.small`  | `x86_64`  | `172.31.38.242` |
| Máy đích ARM | `t4g.small` | `aarch64` | `172.31.40.168` |
| Máy phát tải | `t3.medium` | `x86_64`  | `172.31.38.82`  |

Ba máy cùng AZ `us-east-1a`. Hai máy đích dùng EBS gp3 20 GiB và CPU Credit ở chế độ `Unlimited`.

## Cấu trúc repository

```text
arm-vs-x86/
├── app/          Flask API, workload tính toán, job.py, Dockerfile
├── benchmark/    run.sh, report.lua, summarize.py
├── scripts/      merge_jobs.py, check_image_links.sh, ...
├── infra/        setup.sh (kiểm tra hạ tầng)
├── results/      raw/, retest/, summary/, summary-k1-retest/
├── evidence/     week1/, week2/, week3/
├── docs/         thiết kế, kế hoạch, kết quả, chi phí, Worklog
└── report/       báo cáo tuần 1–3
```

## Cách chạy

**1. Build và push image đa kiến trúc** (chạy ở gốc repository, đã đăng nhập ECR):

```bash
IMAGE=189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1
docker buildx build --platform linux/amd64,linux/arm64 -t $IMAGE --push app/
docker buildx imagetools inspect $IMAGE
```

Nếu chỉ tái lập phép đo, bỏ qua lệnh build và dùng image `v1` đã có.

**2. Chạy Web API** trên từng máy đích:

```bash
docker run -d -p 8080:8080 $IMAGE
curl http://localhost:8080/health
```

**3. Chạy Processing Job** trên từng máy đích:

```bash
docker run --rm $IMAGE python job.py --rounds 20
```

**4. Đo K1–K3** từ máy phát tải (cần `wrk`, `curl`, `python3`):

```bash
export X86_IP=172.31.38.242 ARM_IP=172.31.40.168
bash benchmark/run.sh K1    # tương tự với K2, K3
```

Script warm-up 30 giây, sau đó đo 5 lượt 60 giây mỗi máy, xen kẽ x86 và ARM.

**5. Tổng hợp số liệu:**

```bash
python3 benchmark/summarize.py                # K1–K3, ghi vào results/summary/
python3 scripts/merge_jobs.py results/raw     # K4, ghi vào results/raw/
```

`summarize.py` có các tham số `--raw-dir`, `--out-dir`, `--expected-runs` và `--cv-threshold`.

## Giới hạn của thực nghiệm

- K1 đo lại dùng quy trình riêng (warm-up và nghỉ giữa các lượt khác `run.sh`), và CV vẫn trên ngưỡng 5%.
- `t3` và `t4g` là instance burstable. Trong khoảng CloudWatch đã truy vấn, surplus CPU credit bằng 0.
- Chi phí là ước tính theo giá On-Demand, chưa gồm máy phát tải, S3, ECR, IPv4, data transfer và thuế.

## Tài liệu

- Thiết kế và tương thích: [app-design](docs/app-design.md), [compatibility-plan](docs/compatibility-plan.md), [compatibility-issues](docs/compatibility-issues.md)
- Hạ tầng: [notes-infrastructure](docs/notes-infrastructure.md), [network-config](docs/network-config.md), [iam-config](docs/iam-config.md), [notes-container](docs/notes-container.md)
- Benchmark: [benchmark-plan](docs/benchmark-plan.md), [benchmark-results](docs/benchmark-results.md), [pricing](docs/pricing.md)
- Tiến độ: [Worklog](docs/Worklog.md), [kết quả tuần 2](docs/results-week2.md)
- Báo cáo: [tuần 1](report/bao-cao-tuan-1.md), [tuần 2](report/bao-cao-tuan-2.md), [tuần 3](report/bao-cao-tuan-3.md)

## Bảo mật và vận hành

- Không commit access key, secret key, session token hoặc file `.pem`/`.ppk`.
- Không mở SSH hay API ra `0.0.0.0/0`.
- Stop EC2 khi không dùng; EBS và một số tài nguyên khác vẫn có thể phát sinh phí.
- Không terminate EC2 hoặc xóa EBS khi chưa thống nhất và sao lưu.
