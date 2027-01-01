# Báo cáo kiểm chứng tương thích x86_64 và ARM64 (AWS Graviton2)

## 1. Mục đích và nguyên tắc ghi nhận

Tài liệu này tổng hợp kết quả kiểm chứng thực tế khả năng tương thích đa kiến trúc và các khác biệt kỹ thuật khi đóng gói, triển khai và vận hành cùng một ứng dụng Web API + Processing Job trên hai môi trường EC2 đối chứng: `t3.small` (`x86_64`) và `t4g.small` (`ARM64` / AWS Graviton2).

Nguyên tắc xuyên suốt tài liệu: **chỉ ghi nhận các hạng mục, vấn đề và khác biệt hành vi đã được nhóm thực tế kiểm chứng kèm minh chứng lưu trong repository**; phân định rõ các thư viện/tác vụ nằm ngoài phạm vi thử nghiệm của đề tài.

## 2. Môi trường đối chứng thực tế

| Thành phần               | Máy đích x86                                               | Máy đích ARM                                                |
| ------------------------ | ---------------------------------------------------------- | ----------------------------------------------------------- |
| Instance                 | `bench-x86` (`t3.small`, `i-093034d1f131e60e3`)            | `bench-arm` (`t4g.small`, `i-0e185a40438c39ac6`)            |
| Hệ điều hành & AMI       | Amazon Linux 2023 (`ami-00f520ee0512d18fc`)                | Amazon Linux 2023 (`ami-0b9649a2b81396507`)                 |
| Kiến trúc runtime        | `x86_64` (Intel Xeon, 2 vCPU = 1 nhân vật lý / 2 SMT)      | `aarch64` (AWS Graviton2, 2 vCPU = 2 nhân vật lý độc lập)   |
| Docker platform          | `linux/amd64`                                              | `linux/arm64`                                               |
| Base image & Python      | `python:3.12-slim` (Python `3.12.16`)                      | `python:3.12-slim` (Python `3.12.16`)                       |
| ECR multi-arch tags      | `arm-vs-x86-app:v1` và `arm-vs-x86-app:v2`                 | `arm-vs-x86-app:v1` và `arm-vs-x86-app:v2`                 |

## 3. Bảng kiểm chứng tương thích thực tế (8/8 hạng mục Đạt)

| Hạng mục kiểm chứng                         | Kết quả trên `x86_64` (`t3.small`)                        | Kết quả trên `aarch64` (`t4g.small`)                      | Đánh giá & Minh chứng xác nhận                                                                                   |
| ------------------------------------------- | --------------------------------------------------------- | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| 1. Build & publish ECR multi-arch (`:v1`, `:v2`) | Có manifest `linux/amd64`                                 | Có manifest `linux/arm64`                                 | **Đạt** (`evidence/week3/manifest/ecr-manifest-inspect.txt`, `evidence/week4/manifest/ecr-manifest-v2-inspect.txt`) |
| 2. Pull cùng một image tag trên từng EC2    | Tự động chọn đúng biến thể `linux/amd64`                  | Tự động chọn đúng biến thể `linux/arm64`                  | **Đạt** (`evidence/week2/ecr-image-manifest.png`, `evidence/week4/manifest/ecr-manifest-v2-inspect.jpg`)         |
| 3. Khởi chạy Web API container (Gunicorn 2w)| Chạy ổn định trên cổng `8080`, `0%` lỗi HTTP/socket       | Chạy ổn định trên cổng `8080`, `0%` lỗi HTTP/socket       | **Đạt** (`evidence/week2/t3-container-health.png`, `evidence/week2/t4g-container-health.png`)                    |
| 4. Endpoint `/health`                       | HTTP `200 OK`, trả về `"machine": "x86_64"`               | HTTP `200 OK`, trả về `"machine": "aarch64"`              | **Đạt** (`evidence/week4/infrastructure/ec2-stop-start-x86.png`, `evidence/week4/infrastructure/ec2-stop-start-arm.png`) |
| 5. Endpoint `/hash?n=200000` (SHA-256)      | HTTP `200 OK`, digest khớp chuẩn                          | HTTP `200 OK`, digest khớp 100% với x86                   | **Đạt** (`evidence/week2/t3-compute-api.png`, `evidence/week2/t4g-compute-api.png`)                              |
| 6. Endpoint `/matrix?size=120`              | HTTP `200 OK`, checksum khớp chuẩn                        | HTTP `200 OK`, checksum khớp 100% với x86                 | **Đạt** (`evidence/week2/t3-compute-api.png`, `evidence/week2/t4g-compute-api.png`)                              |
| 7. Processing Job đơn luồng K4a (`1 vCPU`)  | Hoàn thành 5/5 lượt (`5.055 ± 0.025 s`), digest/checksum khớp | Hoàn thành 5/5 lượt (`5.197 ± 0.072 s`), digest/checksum khớp | **Đạt** (`results/raw/job-x86_64-1..5.json`, `results/raw/job-aarch64-1..5.json`, `results/summary/job-summary.md`) |
| 8. Processing Job 2 vCPU K4b & Stop/Start EC2 | K4b hoàn thành 5/5 lượt (`5.090 ± 0.050 s`); container tự sống lại sau Stop/Start (`HTTP 200`) | K4b hoàn thành 5/5 lượt (`2.722 ± 0.035 s`); container tự sống lại sau Stop/Start (`HTTP 200`) | **Đạt** (`results/summary/job-2vcpu-summary.md`, `evidence/week4/infrastructure/ec2-stop-start-verify.txt`)     |

Chuỗi kết quả tính toán tất định được xác nhận khớp tuyệt đối 100% giữa `x86_64` và `aarch64` trên toàn bộ các lượt gọi Web API, K4a (1 vCPU), K4b (2 vCPU `process`) và phép thử GIL (`thread`):

- **SHA-256 Digest (`n=200000`):** `9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2`
- **Matrix Checksum (`size=120`):** `e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549`

## 4. Các vấn đề và khác biệt kỹ thuật thực tế nhóm đã gặp và xử lý

Trong suốt quá trình triển khai từ Tuần 1 đến Tuần 4, ứng dụng Python/Flask/Gunicorn chuẩn hóa không gặp lỗi chặn thực thi (như `exec format error`), nhưng nhóm đã trực tiếp gặp, kiểm chứng và xử lý **4 điểm khác biệt kỹ thuật thực tế** sau khi làm việc với môi trường Multi-arch & ARM64:

### 4.1. Cấu trúc OCI Image Index và Attestation Manifest trên Amazon ECR

- **Hiện tượng thực tế:** Khi build và đẩy image đa kiến trúc `:v1` bằng Docker Buildx mặc định lên ECR, lệnh `docker buildx imagetools inspect` xuất hiện thêm 2 mục có `Platform: unknown/unknown` bên cạnh `linux/amd64` và `linux/arm64` (`evidence/week3/manifest/ecr-manifest-inspect.txt`). Ở Tuần 4, khi build native riêng từng kiến trúc (`:v2-amd64` và `:v2-arm64`) trên từng EC2 rồi hợp nhất bằng `docker buildx imagetools create -t ...:v2`, manifest `:v2` tạo chuẩn `application/vnd.docker.distribution.manifest.list.v2+json` gọn đúng 2 mục `linux/amd64` và `linux/arm64` (`evidence/week4/manifest/ecr-manifest-v2-inspect.txt`).
- **Nguyên nhân & Cách xử lý:** BuildKit thế hệ mới mặc định đính kèm provenance/SBOM attestation dưới dạng manifest `unknown/unknown` trong OCI Image Index. Khi kiểm chứng trên ECR Console hoặc CLI, cần đối chiếu đúng trường `Platform` (`linux/amd64` và `linux/arm64`) thay vì chỉ đếm số lượng image artifact trong repository.

### 4.2. Biên dịch công cụ benchmark native (`wrk`) trên Amazon Linux 2023

- **Hiện tượng thực tế:** Khi chuẩn bị công cụ phát tải HTTP hiệu năng cao trên Amazon Linux 2023, gói `wrk` không có sẵn dưới dạng package cài thẳng qua `dnf` trong kho mặc định.
- **Cách xử lý:** Nhóm cài bộ công cụ biên dịch hệ thống (`gcc`, `make`, `perl`, `git`, `openssl-devel`) và biên dịch `wrk 4.2.0` trực tiếp từ mã nguồn theo đúng kiến trúc CPU của máy chạy (`evidence/week3/infrastructure/2026-12-23_H4-loadgen-wrk-version.png`), đảm bảo binary thực thi native ổn định.

### 4.3. Khác biệt lớn về khả năng mở rộng 2 vCPU: Python GIL và Nhân vật lý thật (Graviton2) so với SMT (`t3.small`)

- **Hiện tượng thực tế đã đo:**
  1. Khi nâng cấp `app/job.py` lên `--workers 2` nhưng dùng đa luồng `--executor thread` (`ThreadPoolExecutor`), thời gian chạy trên ARM không giảm mà còn **tăng vọt từ `5.197 s` lên `6.003 s`** (`evidence/week4/benchmark/gil-check-thread-aarch64.json`), trên x86 cũng tăng nhẹ lên `5.214 s` (`evidence/week4/benchmark/gil-check-thread-x86_64.json`).
  2. Khi chuyển sang đa tiến trình `--executor process` (`ProcessPoolExecutor`), `docker stats` xác nhận cả hai máy đều ăn trọn 2 vCPU (`198.37%` trên x86 và `200.90%` trên ARM). Tuy nhiên, `t4g.small` (ARM) giảm mạnh thời gian xuống **`2.722 s`** (tăng tốc **`1.91×`**), trong khi `t3.small` (x86) giữ nguyên ở **`5.090 s`** (`Speedup = 0.99×`).
- **Nguyên nhân kỹ thuật & Bài học khi chuyển sang ARM Graviton:**
  - Trên CPython `3.12`, vòng lặp tính toán ma trận Python thuần giữ chặt Global Interpreter Lock (GIL), khiến đa luồng (`threading`) bị tuần tự hóa và chịu thêm chi phí tranh chấp khóa trên đa nhân ARM. Bắt buộc phải dùng mô hình đa tiến trình (`ProcessPoolExecutor` hoặc nhiều Gunicorn workers) để vượt GIL.
  - Ở phân khúc 2 vCPU, **`t4g.small` cung cấp 2 nhân vật lý Arm Neoverse N1 độc lập**, trong khi **`t3.small` cung cấp 2 luồng Hyper-Threading (SMT) chia sẻ chung 1 nhân vật lý Intel Xeon duy nhất**. Do đó, để khai thác được ưu thế hiệu năng/chi phí của Graviton2, ứng dụng phải được cấu hình chạy song song đa tiến trình trên đủ số nhân vật lý.

### 4.4. Hành vi phục hồi dịch vụ sau chu kỳ Stop/Start EC2

- **Hiện tượng & Kiểm chứng thực tế:** Trong môi trường Learner Lab cần tắt/bật máy giữa các phiên làm việc, sau khi `Stop` rồi `Start` lại 3 instance EC2, địa chỉ **Public IPv4 thay đổi** nhưng **Private IPv4 giữ nguyên 100%** (`172.31.38.242`, `172.31.40.168`, `172.31.38.82`). Khi dịch vụ `docker` được bật `systemctl enable docker` và container gắn cờ `--restart unless-stopped`, cả container `x86_64` lẫn `aarch64` đều tự động khởi chạy lại ngay khi hệ điều hành boot và phản hồi `/health` HTTP `200 OK` mà không cần cấu hình lại (`evidence/week4/infrastructure/ec2-stop-start-verify.txt`).

## 5. Phạm vi chưa kiểm chứng (Ngoài phạm vi thực nghiệm của đề tài)

Để đảm bảo tính trung thực khoa học, nhóm ghi rõ các thành phần **nằm ngoài phạm vi** của ứng dụng chuẩn hóa trong dự án này và không suy rộng kết luận tương thích sang chúng khi chưa đo thực tế:

- Các thư viện mở rộng phụ thuộc biên dịch C/C++/Rust/Fortran phức tạp hoặc wheel nhị phân đóng gói riêng theo nền tảng (ví dụ `numpy`, `scipy`, `cryptography`, `psycopg2`, `pytorch`).
- Các đoạn mã tối ưu hóa cấp thấp phụ thuộc tập lệnh SIMD đặc thù kiến trúc (như `AVX2`/`AVX-512` trên x86 hoặc `NEON`/`SVE` trực tiếp trên ARM).
- Ứng dụng có trạng thái ghi đĩa nặng (stateful database I/O) hoặc phụ thuộc agent/driver nhân Linux độc quyền chỉ phát hành cho `x86_64`.

## 6. Danh mục minh chứng đối chiếu trong Repository

- Manifest đa kiến trúc `:v1` & `:v2`: `evidence/week2/ecr-image-manifest.png`, `evidence/week3/manifest/ecr-manifest-inspect.txt`, `evidence/week4/manifest/ecr-manifest-v2-inspect.txt`, `evidence/week4/manifest/ecr-manifest-v2-inspect.jpg`
- Sức khỏe container & tính đúng đắn API: `evidence/week2/t3-container-health.png`, `evidence/week2/t4g-container-health.png`, `evidence/week2/t3-compute-api.png`, `evidence/week2/t4g-compute-api.png`
- Phục hồi sau Stop/Start EC2: `evidence/week4/infrastructure/ec2-stop-start-verify.txt`, `evidence/week4/infrastructure/ec2-stop-start-x86.png`, `evidence/week4/infrastructure/ec2-stop-start-arm.png`
- Kiểm chứng K4a (1 vCPU), K4b (2 vCPU), `docker stats` & Python GIL: `results/summary/job-summary.md`, `results/summary/job-2vcpu-summary.md`, `evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.txt`, `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.txt`, `evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.jpg`, `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.jpg`, `evidence/week4/benchmark/gil-check-thread-x86_64.json`, `evidence/week4/benchmark/gil-check-thread-aarch64.json`, `evidence/week4/benchmark/k4b-arm-runs-and-gil-check.jpg`
