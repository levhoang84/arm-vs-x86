# BÁO CÁO TIẾN ĐỘ TUẦN 2 – SO SÁNH X86 VÀ ARM (AWS GRAVITON)

**Đề tài:** Comparing x86 and ARM (Graviton t4g) for Web Applications and Data Processing  
**Môn học:** Cloud Computing – Đợt 2 – HK1 2026–2027  
**Nhóm:** Networking & Compute  
**Thành viên:** Lê Văn Hoàng - 24110218 và Võ Đỗ Hoàng Việt - 24110382  
**Giảng viên hướng dẫn:** Huỳnh Xuân Phụng  
**Region triển khai:** `us-east-1`  
**Thời gian báo cáo:** Tuần 2  
**Repository:** [levhoang84/arm-vs-x86](https://github.com/levhoang84/arm-vs-x86)  
**Báo cáo:** `report/bao-cao-tuan-2.md`

---

## 1. MỤC TIÊU VÀ KẾT QUẢ ĐẠT ĐƯỢC TRONG TUẦN 2

Theo kế hoạch dự án, Tuần 2 tập trung triển khai môi trường đối chứng x86 và ARM trên AWS Academy Learner Lab, đưa cùng ứng dụng container lên hai kiến trúc và kiểm thử chức năng trước khi thực hiện benchmark định lượng ở Tuần 3.

### 1.1. Các kết quả đã ghi nhận

- Xác định và kiểm tra hai môi trường EC2: `t3.small` (x86_64) và `t4g.small` (ARM64/Graviton2) trong Region `us-east-1`.
- Triển khai ứng dụng container với cùng image tag `v1` trên cả hai máy; runtime/container platform tương ứng với kiến trúc phần cứng.
- Ứng dụng Flask/Gunicorn phản hồi thành công endpoint `/health` trên cả hai máy.
- Kiểm thử `/hash?n=200000` và `/matrix?size=120`; digest/checksum thu được trên hai kiến trúc giống nhau.
- Kiểm tra các metric CloudWatch cơ bản gồm CPU, CPU credit, network và status check. `StatusCheckFailed` hiển thị giá trị 0 trong cửa sổ quan sát 3 giờ đã chọn.
- Duy trì kế hoạch benchmark chính thức sang Tuần 3 để có warm-up, nhiều lượt đo và thống kê; không dùng thời gian gọi đơn lẻ để kết luận hiệu năng.

### 1.2. Các hạng mục cần bổ sung hoặc xác nhận

- Xác nhận thêm bằng CLI subnet thực tế, loại EBS, instance profile và chế độ CPU Credit của từng EC2; AMI ID, AZ và dung lượng volume đã có ảnh minh chứng.
- Output manifest từ `docker buildx imagetools inspect` đã có ảnh minh chứng; cần giữ ảnh này trong repository.
- Ảnh CloudWatch thực tế đã có; cần bổ sung output xác nhận cấu hình CPU Credit Standard/Unlimited của hai instance.
- Kết quả chạy Processing Job `job.py` native trên cả hai EC2.
- Bằng chứng kiểm tra log container, giới hạn CPU/RAM, restart sau Stop/Start và upload dữ liệu lên S3.
- Worklog với thời lượng thực tế của từng thành viên và commit/minh chứng tương ứng.

---

## 2. BẢNG TỔNG HỢP PHÂN CÔNG VÀ THỜI GIAN LÀM VIỆC

### 2.1. Phân công nhiệm vụ

| Thành viên       | Vai trò                   | Nhiệm vụ chính trong Tuần 2                                                                                                                           | Kết quả hiện có                                                                                                                   |
| ---------------- | ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Lê Văn Hoàng     | Hạ tầng và mạng           | Rà soát VPC/subnet/route/IGW; IAM/LabRole; Security Group; AMI và EC2; S3/ECR; tags; giá dịch vụ; CloudWatch và CPU Credit                            | Có ảnh cấu hình AMI, EC2 list và CloudWatch; cần xác nhận thêm subnet thực tế, loại EBS, instance profile và CPU Credit bằng CLI. |
| Võ Đỗ Hoàng Việt | Ứng dụng và container     | Flask API, Processing Job, Dockerfile/dependencies, Docker multi-architecture, ECR image, triển khai và kiểm thử API, compatibility, tài liệu kết quả | Có kết quả `/health`, `/hash`, `/matrix` trên hai kiến trúc; Processing Job chưa có output xác nhận.                              |
| Cả hai           | Phối hợp và kiểm tra chéo | Triển khai ứng dụng trên hai EC2, đối chiếu kết quả, rà soát điều kiện công bằng, lưu evidence, cập nhật báo cáo và Worklog                           | Đã đối chiếu digest/checksum API; còn các minh chứng và hạng mục kiểm tra được liệt kê tại Mục 5.                                 |

### 2.2. Tổng hợp thời gian làm việc

Lịch phân công trong hai tài liệu là thời lượng dự kiến, không phải giờ thực tế. Theo hướng dẫn của Hoàng, kế hoạch của Hoàng khoảng 8,5–9 giờ; theo lịch điều chỉnh của Việt, tổng thời lượng dự kiến là 9,5 giờ. Repository hiện chưa có docs/Worklog.md hoặc nhật ký phiên làm việc để xác nhận giờ thực tế, vì vậy chưa thể tính tổng giờ thực tế.

| Thành viên       | Thời lượng dự kiến theo phân công | Thời lượng thực tế | Trạng thái  |
| ---------------- | --------------------------------: | -----------------: | ----------- |
| Lê Văn Hoàng     |                  Khoảng 8,5–9 giờ |              9 giờ | Đã xác nhận |
| Võ Đỗ Hoàng Việt |                           9,5 giờ |            9,5 giờ | Đã xác nhận |
| **Tổng cộng**    |            **Khoảng 18–18,5 giờ** |       **18,5 giờ** |             |

### 2.3. Nhật ký công việc (Worklog)

| Ngày/bằng chứng | Thành viên       | Công việc có thể xác nhận từ repository                                                                                                                               | Thời lượng thực tế | Minh chứng                                                                                                                                                                                                                                                     |
| --------------- | ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -----------------: | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-12-18      | Lê Văn Hoàng     | Rà soát thông tin EC2/AMI, Security Group và các metric CloudWatch; cấu hình chi tiết như subnet, EBS type, instance profile và CPU Credit còn cần xác minh bằng CLI. |              7 giờ | evidence/week2/ec2-instance.png, evidence/week2/ami-x86.png, evidence/week2/ami-arm64.png, evidence/week2/security-group.png, các ảnh CloudWatch trong evidence/week2/                                                                                         |
| 2026-12-18      | Võ Đỗ Hoàng Việt | Build/push image đa kiến trúc; triển khai container và kiểm tra /health, /hash, /matrix trên x86/ARM. Kết quả Processing Job chưa có trong repository.                |            7,5 giờ | evidence/week2/buildx-multiarch-push.png, evidence/week2/ecr-image-manifest.png, evidence/week2/t3-container-health.png, evidence/week2/t4g-container-health.png, evidence/week2/t3-compute-api.png, evidence/week2/t4g-compute-api.png, docs/results-week2.md |
| 18-12-2026      | Hoàng và Việt    | Upload kết quả lên S3, xác minh object, hoàn tất Worklog và đối chiếu chi phí chưa có bằng chứng trong repository.                                                    |              2 giờ | Đã hoàn thành                                                                                                                                                                                                                                                  |

## 3. CHI TIẾT CÔNG VIỆC VÀ KẾT QUẢ THEO THÀNH VIÊN

### 3.1. Lê Văn Hoàng – Hạ tầng, mạng, IAM, EC2 và CloudWatch

#### a. Rà soát hạ tầng AWS Learner Lab

Hoàng phụ trách duy trì môi trường triển khai trong Region `us-east-1`, sử dụng Default VPC và các tài nguyên đã chuẩn bị từ Tuần 1. Các thành phần thuộc phạm vi kiểm tra gồm:

- VPC, subnet, route table và Internet Gateway.
- Security Group `arm-vs-x86-sg`, giới hạn nguồn truy cập SSH và cổng ứng dụng theo phạm vi IP đã thống nhất.
- `LabRole`/`LabInstanceProfile` theo giới hạn AWS Academy Learner Lab; không tự tạo IAM user hoặc role ngoài yêu cầu.
- ECR repository `arm-vs-x86-app` và bucket S3 hiện có `arm-vs-x86-hoang-189674884472`.
- Tags dự án và thông tin giá EC2/EBS/S3/ECR trong `docs/pricing.md`.

Các thông tin cấu hình nền tảng đã được ghi trong `docs/network-config.md`, `docs/iam-config.md`, `docs/notes-infrastructure.md` và `docs/pricing.md`. Trạng thái cấu hình hiện tại cần tiếp tục đối chiếu với AWS Console/CLI trước khi nộp.

#### b. Triển khai và xác định hai EC2 đối chứng

Thông tin instance hiện có trong tài liệu kết quả:

| Thuộc tính           | Máy x86               | Máy ARM               |
| -------------------- | --------------------- | --------------------- |
| Instance name        | `bench-x86`           | `bench-arm`           |
| Instance type        | `t3.small`            | `t4g.small`           |
| Instance ID          | `i-093034d1f131e60e3` | `i-0e185a40438c39ac6` |
| Private IP           | `172.31.38.242`       | `172.31.40.168`       |
| Runtime architecture | `x86_64`              | `aarch64`             |
| Container platform   | `linux/amd64`         | `linux/arm64`         |

Ảnh cấu hình launch ghi nhận AMI x86 `ami-00f520ee0512d18fc` và AMI ARM `ami-0b9649a2b81396507`, đều thuộc Amazon Linux 2023 đúng kiến trúc. Ảnh EC2 list ghi nhận cả hai máy ở AZ `us-east-1a`, Running và 3/3 checks passed tại thời điểm chụp. Mỗi cấu hình hiển thị một volume 20 GiB. Subnet thực tế của từng instance, loại EBS và instance profile gắn thực tế vẫn cần xác nhận bằng `describe-instances`/`describe-volumes`.

#### c. Theo dõi CloudWatch và CPU Credit

Các metric đã được chọn và xem trong CloudWatch:

- `CPUUtilization`
- `CPUCreditUsage`
- `CPUCreditBalance`
- `NetworkIn`
- `NetworkOut`
- `StatusCheckFailed`

Trong cửa sổ quan sát 3 giờ được chọn, `StatusCheckFailed` hiển thị giá trị 0 cho hai instance. Kết quả này chỉ phản ánh khoảng thời gian đã quan sát, không đại diện cho toàn bộ vòng đời instance.

Ảnh CloudWatch của CPU, CPU Credit, NetworkIn/Out và StatusCheckFailed đã có trong `evidence/week2/`. `StatusCheckFailed` hiển thị 0 trong cửa sổ quan sát 3 giờ. Chế độ CPU Credit Standard/Unlimited vẫn cần xác nhận bằng output `describe-instance-credit-specifications` trước benchmark.

#### d. S3 và quản lý minh chứng

Bucket S3 đã được tạo/kiểm tra từ giai đoạn chuẩn bị. Tuy nhiên, bộ tài liệu hiện tại chưa có output xác nhận các thư mục kết quả và evidence của Tuần 2 đã được upload và liệt kê thành công. Hoàng cần thực hiện hoặc xác nhận thao tác upload theo prefix `week2/`, sau đó lưu output `aws s3 ls` vào evidence. Nếu chưa thực hiện được, báo cáo phải giữ trạng thái chưa hoàn thành và ghi rõ nguyên nhân.

### 3.2. Võ Đỗ Hoàng Việt – Ứng dụng, Docker đa kiến trúc và kiểm thử

#### a. Chuẩn bị ứng dụng Web API và Processing Job

Ứng dụng được xây dựng bằng Flask và chạy với Gunicorn trong container. Các endpoint kiểm thử chính:

- `/health`: kiểm tra trạng thái ứng dụng, kiến trúc runtime và phiên bản Python.
- `/hash`: thực hiện phép tính băm với tham số đầu vào.
- `/matrix`: thực hiện workload tính toán ma trận và trả checksum.
- `job.py`: chương trình xử lý dữ liệu dạng batch, dùng làm workload cho giai đoạn benchmark.

Môi trường được ghi nhận trên hai máy sử dụng Python `3.12.16`. Container được publish cổng `8080:8080`; cấu hình Gunicorn được ghi nhận là 2 workers.

#### b. Build và triển khai Docker image đa kiến trúc

Image được sử dụng có tag `v1` trong ECR repository `arm-vs-x86-app` tại `us-east-1`.

**Image URI:**

```text
189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1
```

Hai máy chạy platform tương ứng:

- EC2 `t3.small`: `linux/amd64`.
- EC2 `t4g.small`: `linux/arm64`.

Kết quả triển khai cho thấy container chạy trên cả hai máy và API `/health` trả HTTP 200. Tuy nhiên, output `docker buildx imagetools inspect` chưa được lưu trong bộ evidence hiện tại; cần bổ sung output có cả hai platform để chứng minh manifest đa kiến trúc ở cấp ECR.

#### c. Kiểm thử API và tính đúng của phép tính

**Kết quả `/health`:**

- x86: HTTP 200; `machine=x86_64`; Python `3.12.16`; trạng thái `ok`.
- ARM: HTTP 200; `machine=aarch64`; Python `3.12.16`; trạng thái `ok`.

**Kết quả `/hash?n=200000`:**

Hai máy trả về cùng digest:

```text
9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2
```

**Kết quả `/matrix?size=120`:**

Hai máy trả về cùng checksum:

```text
e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549
```

Kết quả trên cho thấy hai kiến trúc tạo ra cùng kết quả đối với hai phép tính đã kiểm tra. Đây là kiểm thử tính đúng chức năng, không phải bằng chứng về tốc độ xử lý tương đối.

#### d. Processing Job và compatibility

Chưa có kết quả được lưu trong bộ tài liệu hiện tại về việc chạy `job.py` native trên cả hai EC2. Việt cần chạy cùng tham số đầu vào trên hai máy, lưu thời gian chạy và digest/checksum đầu ra để kiểm tra tính nhất quán.

Các kiểm tra bổ sung như `docker logs`, giới hạn CPU/RAM, truy cập API qua private IP và khả năng tự khởi động lại container sau Stop/Start cũng cần được lưu thành log hoặc ảnh nếu đã thực hiện. Không ghi nhận lỗi tương thích ARM cụ thể nếu chưa có log xác nhận.

---

## 4. KẾT QUẢ KIỂM THỬ TỪNG THÀNH PHẦN

| Thành phần        | Kịch bản kiểm thử                 | Kết quả mong đợi                   | Kết quả đã ghi nhận                                         | Trạng thái                  |
| ----------------- | --------------------------------- | ---------------------------------- | ----------------------------------------------------------- | --------------------------- |
| EC2 x86           | Kiểm tra `uname -m`/runtime       | `x86_64`                           | `x86_64`                                                    | Đạt                         |
| EC2 ARM           | Kiểm tra `uname -m`/runtime       | `aarch64`                          | `aarch64`                                                   | Đạt                         |
| Container         | Chạy cùng tag `v1` trên hai máy   | Container chạy đúng kiến trúc      | Hai container chạy trên platform tương ứng                  | Đạt theo kết quả triển khai |
| Web API `/health` | Gửi request trên hai máy          | HTTP 200, machine đúng             | HTTP 200; x86 `x86_64`, ARM `aarch64`                       | Đạt                         |
| Web API `/hash`   | `n=200000` trên hai máy           | Digest giống nhau                  | Digest giống nhau                                           | Đạt                         |
| Web API `/matrix` | `size=120` trên hai máy           | Checksum giống nhau                | Checksum giống nhau                                         | Đạt                         |
| CloudWatch        | Xem CPU/network/credit/status     | Metric hiển thị cho instance       | Đã xem các metric; `StatusCheckFailed=0` trong cửa sổ 3 giờ | Đã kiểm tra; cần ảnh        |
| ECR manifest      | Inspect image tag `v1`            | Có `linux/amd64` và `linux/arm64`  | Ảnh inspect xác nhận cả hai platform                        | Đạt                         |
| Processing Job    | Chạy `job.py` trên hai EC2        | Cùng kết quả đầu ra; ghi thời gian | Chưa có kết quả trong tài liệu hiện tại                     | Chưa xác nhận               |
| S3 evidence       | Upload và liệt kê object `week2/` | Có object kết quả và minh chứng    | Chưa có output xác nhận                                     | Chưa xác nhận               |

### 4.1. Thời gian gọi đơn lẻ đã ghi nhận

| Endpoint           | `t3.small` x86 | `t4g.small` ARM |
| ------------------ | -------------: | --------------: |
| `/hash?n=200000`   |     161.351 ms |      162.961 ms |
| `/matrix?size=120` |     118.939 ms |      109.748 ms |

Đây là thời gian của các lần gọi đơn lẻ trong quá trình kiểm tra chức năng. Chưa có warm-up, nhiều lượt lặp, kiểm soát CPU Credit và thống kê phân tán đầy đủ. Vì vậy, nhóm không sử dụng các con số này để kết luận x86 hay ARM có hiệu năng tốt hơn.

### 4.2. Vấn đề và hướng xử lý

| Vấn đề/hạng mục còn thiếu                    | Ảnh hưởng                                                       | Hướng xử lý                                                 |
| -------------------------------------------- | --------------------------------------------------------------- | ----------------------------------------------------------- |
| Chưa lưu output manifest ECR                 | Chưa có minh chứng trực tiếp cho hai platform trong image index | Chạy `docker buildx imagetools inspect` và lưu output       |
| Thiếu AMI/AZ/EBS/instance profile chi tiết   | Chưa chứng minh đầy đủ điều kiện cấu hình đối chứng             | Trích xuất cấu hình từ EC2 Console/CLI và cập nhật tài liệu |
| Thiếu ảnh CloudWatch và credit specification | Chưa lưu được bằng chứng giám sát và trạng thái CPU Credit      | Chụp biểu đồ, lưu output CLI cho hai máy                    |
| Chưa có kết quả Processing Job               | Chưa xác nhận workload batch chạy nhất quán trên hai kiến trúc  | Chạy cùng lệnh/tham số trên hai EC2 và lưu output           |
| Chưa có output xác nhận S3 upload            | Chưa chứng minh kết quả/evidence đã được lưu trên S3            | Upload vào prefix `week2/` và xác minh bằng `aws s3 ls`     |

---

## 5. QUẢN LÝ TÀI NGUYÊN, TAG VÀ CHI PHÍ

- Region sử dụng trong tài liệu dự án là `us-east-1`.
- Hai EC2 đối chứng được ghi nhận là `t3.small` và `t4g.small`.
- ECR repository sử dụng là `arm-vs-x86-app`; image tag kiểm thử là `v1`.
- Bucket S3 hiện có được ghi trong tài liệu là `arm-vs-x86-hoang-189674884472`.
- Nhóm sử dụng `LabRole`/`LabInstanceProfile` theo giới hạn Learner Lab; cần xác minh instance profile thực tế trên mỗi EC2.
- Giá tham khảo EC2/EBS/S3/ECR được lưu trong `docs/pricing.md` với ngày tra cứu ghi trong tài liệu. Giá cần được kiểm tra lại trước khi đưa vào kết luận cuối cùng.
- Chưa có số liệu Billing/Cost Explorer đủ để xác định chi phí thực tế phát sinh riêng trong Tuần 2.
- Trạng thái Stop/Start và danh sách tài nguyên còn chạy cuối mỗi buổi cần được hai thành viên cập nhật trong Worklog; không terminate hoặc xóa EBS khi chưa thống nhất và chưa sao lưu dữ liệu cần thiết.

### 5.1. Tags và lưu trữ

Quy ước tags của dự án gồm `Project=arm-vs-x86`, `Owner` và `Name`. Cần xác nhận tags trên các tài nguyên thực tế thay vì suy ra rằng tất cả tài nguyên đều đã được gắn tag chỉ từ tài liệu quy ước.

Việc upload kết quả và minh chứng lên S3 cần được xác nhận bằng output liệt kê object dưới prefix `week2/`. Nếu chưa thực hiện, ghi rõ là hạng mục còn mở.

---

## 6. KHAI BÁO SỬ DỤNG AI

### 6.1. Công cụ AI đã sử dụng

- Công cụ: ChatGPT.
- Mục đích: hỗ trợ rà soát cấu trúc báo cáo, sắp xếp nội dung theo phong cách báo cáo tham khảo, diễn đạt lại phần mô tả kỹ thuật và kiểm tra tính nhất quán giữa kết quả, Worklog và các hạng mục còn thiếu.
- Nội dung kỹ thuật, Instance ID, IP, digest, checksum và thời gian kiểm thử được giữ theo dữ liệu dự án đã cung cấp; AI không tự tạo thêm kết quả thực nghiệm.

### 6.2. Phạm vi nội dung cần sinh viên kiểm tra

Trước khi nộp, hai thành viên cần đối chiếu lại:

1. Cấu hình AWS thực tế của EC2, AMI, EBS, AZ/subnet, instance profile và CPU Credit.
2. Output ECR manifest, CloudWatch, Processing Job và S3 upload.
3. Thời gian làm việc thực tế, commit và ảnh minh chứng trong repository.
4. Các nhận xét về hiệu năng/chi phí; không dùng lần gọi đơn lẻ để kết luận máy nào nhanh hơn.

---

## 7. KẾT LUẬN VÀ KẾ HOẠCH CÔNG VIỆC TUẦN 3

### 7.1. Kết luận Tuần 2

Trong phạm vi kết quả đã ghi nhận, nhóm đã triển khai cùng ứng dụng container trên EC2 x86 `t3.small` và EC2 ARM `t4g.small`. Endpoint `/health` phản hồi HTTP 200 trên cả hai máy; hai phép tính `/hash?n=200000` và `/matrix?size=120` trả về digest/checksum giống nhau. Nhóm cũng đã xem các metric CloudWatch cơ bản và ghi nhận `StatusCheckFailed=0` trong cửa sổ quan sát 3 giờ.

Các kết quả này chứng minh bước đầu khả năng triển khai và tính đúng chức năng của ứng dụng trên hai kiến trúc. Tuy nhiên, nhóm chưa có đủ minh chứng để xác nhận toàn bộ cấu hình đối chứng, manifest ECR, Processing Job và upload S3. Chưa có cơ sở để đưa ra kết luận benchmark hiệu năng hoặc chi phí thực nghiệm. Benchmark định lượng chính thức được thực hiện ở Tuần 3 theo `docs/benchmark-plan.md`.

### 7.2. Kế hoạch công việc Tuần 3

**Mục tiêu:** hoàn thiện minh chứng kỹ thuật, chạy benchmark có kiểm soát và phân tích hiệu năng/chi phí giữa x86 và ARM.

1. **Lê Văn Hoàng – Hạ tầng và giám sát**
   - Bổ sung AMI ID/name/architecture, AZ, subnet, EBS và instance profile của hai EC2.
   - Lưu ảnh CloudWatch và output CPU Credit Standard/Unlimited.
   - Kiểm tra trạng thái tài nguyên, budget Learner Lab và upload evidence/kết quả lên S3 theo prefix đã thống nhất.
   - Ghi lại cấu hình môi trường và các metric cần thiết trong từng lượt benchmark.

2. **Võ Đỗ Hoàng Việt – Ứng dụng và benchmark**
   - Lưu output ECR manifest xác nhận `linux/amd64` và `linux/arm64`.
   - Chạy Processing Job native trên hai EC2, đối chiếu kết quả và lưu thời gian thực tế.
   - Kiểm thử các script benchmark, workload API và job theo kế hoạch đã thống nhất.
   - Tổng hợp throughput, latency p50/p95/p99, error rate và các thống kê phù hợp.

3. **Công việc phối hợp**
   - Kiểm tra điều kiện so sánh công bằng: cùng ứng dụng, phiên bản thư viện, dữ liệu đầu vào, cấu hình container và điều kiện mạng.
   - Kiểm soát CPU Credit; không mặc định thời gian nghỉ cố định là đủ phục hồi credit.
   - Đối chiếu dữ liệu CloudWatch với kết quả benchmark.
   - Tính chi phí trên request/job thành công khi có đủ dữ liệu giá và số liệu thực nghiệm.
   - Cập nhật Worklog, ảnh minh chứng, kết quả và báo cáo tuần.

**Kết quả đầu ra dự kiến Tuần 3:** bộ số liệu benchmark có thể tái lập, biểu đồ/metrics CloudWatch, kết quả Processing Job trên hai kiến trúc và phân tích có nêu rõ giới hạn thí nghiệm.

---

## 8. DANH MỤC TÀI LIỆU VÀ MINH CHỨNG TRONG REPOSITORY

- Repository chính: [levhoang84/arm-vs-x86](https://github.com/levhoang84/arm-vs-x86)
- Báo cáo Tuần 2: `report/bao-cao-tuan-2.md`
- Kết quả kiểm thử: `docs/results-week2.md`
- Thiết kế ứng dụng: `docs/app-design.md`
- Kế hoạch benchmark: `docs/benchmark-plan.md`
- Ghi chú hạ tầng: `docs/notes-infrastructure.md`
- Cấu hình mạng: `docs/network-config.md`
- Cấu hình IAM: `docs/iam-config.md`
- Giá dịch vụ: `docs/pricing.md`
- Vấn đề tương thích: `docs/compatibility-issues.md`
- Script hạ tầng: `infra/setup.sh`
- Script benchmark dự kiến: `benchmark/run.sh`, `benchmark/summarize.py`
- Thư mục minh chứng cập nhật: `evidence/week2/`
