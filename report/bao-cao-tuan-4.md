# BÁO CÁO NGHIỆM THU TUẦN 4 & TỔNG KẾT ĐỀ TÀI – SO SÁNH X86 VÀ ARM (AWS GRAVITON)

**Đề tài:** Comparing x86 and ARM (Graviton t4g) for Web Applications and Data Processing  
**Môn học:** Cloud Computing – Đợt 2 – HK1 2026–2027  
**Nhóm:** Networking & Compute  
**Thành viên:** Lê Văn Hoàng – 24110218 và Võ Đỗ Hoàng Việt – 24110382  
**Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng  
**Region triển khai:** `us-east-1` (US East – N. Virginia)  
**Thời gian báo cáo:** Tuần 4 (Nghiệm thu cuối kỳ)  
**Repository:** [levhoang84/arm-vs-x86](https://github.com/levhoang84/arm-vs-x86)  
**Báo cáo:** `report/bao-cao-tuan-4.md`  
**Video Demo nghiệm thu (≤ 10 phút):** [Xem trên Google Drive](https://drive.google.com/file/d/1sjCJUL4wWoBph4wR7_y_jD5Rx7cojwvN/view?usp=sharing)

---

## 1. MỤC TIÊU TUẦN 4 VÀ KẾT QUẢ NGHIỆM THU ĐẠT ĐƯỢC

Tiếp nối điểm mốc cuối Tuần 3 đã được xác nhận (`bd5f246`), trong Tuần 4 nhóm tập trung giải quyết dứt điểm toàn bộ các hạng mục hoàn thiện và nghiệm thu theo định hướng của Giảng viên, đồng thời bảo toàn nguyên vẹn 100% tập dữ liệu gốc Tuần 3 (`results/raw/`, `results/retest/`) và image đa kiến trúc `arm-vs-x86-app:v1`.

### 1.1. Sáu kết quả trọng tâm đã hoàn thành trong Tuần 4

1. **Đóng hoàn chỉnh hạng mục lưu trữ Amazon S3 (`week1/`, `week2/`, `week3/`, `week4/`):** Xây dựng script `scripts/verify_s3.sh` trong repository để đồng bộ toàn bộ dữ liệu thực nghiệm, tài liệu kỹ thuật, báo cáo và xuất kết quả xác nhận bằng `aws s3 ls --recursive --human-readable --summarize` lưu trực tiếp vào `evidence/week4/s3/`.
2. **Mở rộng Processing Job lên đủ 2 vCPU (K4b) và làm rõ bản chất kiến trúc:** Nâng cấp `app/job.py` hỗ trợ chạy song song đa tiến trình (`--workers 2 --executor process`, cùng tùy chọn đối chứng `--executor thread`), phát hành image đa kiến trúc `arm-vs-x86-app:v2` riêng biệt. Thực nghiệm 1 lượt warm-up + 5 lượt chính thức cho thấy container khai thác trọn 2 vCPU (`198.37%` trên x86 và `200.90%` trên ARM theo `docker stats`), digest và checksum khớp tuyệt đối 10/10 lượt. Trên `t4g.small` (2 nhân vật lý Graviton2 thật), thời gian hoàn thành giảm từ `5.197 s` xuống **`2.722 s`** (Speedup `1.91×`), nhanh hơn `t3.small` (`5.090 s`, 1 nhân vật lý / 2 luồng SMT) tới **`46.52%`** và giảm **`55.83%`** chi phí mỗi job.
3. **Chốt dứt điểm kịch bản K1 (`/health`):** Thực hiện 1 phiên đo kiểm soát chặt trên `bench-loadgen` (warm-up 60 giây, nghỉ giữa các lượt, kiểm tra `CPUCreditBalance > 106 credits` và không có tải nền). Kết quả đạt `0.000%` lỗi HTTP/socket nhưng độ biến thiên vẫn vượt ngưỡng `5%` (`CV = 36.46%` trên x86; `44.16%` trên ARM). Nhóm dừng đo lặp theo quy tắc khoa học và chính thức xếp K1 ngoài phạm vi so sánh hiệu năng – chi phí ổn định `CV < 5%`, chỉ giữ vai trò xác nhận baseline kết nối HTTP.
4. **Chuẩn hóa báo cáo tương thích ARM và liên kết hình ảnh:** Cập nhật `docs/compatibility-issues.md` chỉ ghi nhận các vấn đề và hành vi thực tế đã kiểm chứng (manifest OCI multi-arch `:v1` & `:v2`, biên dịch native `wrk`, hành vi phục hồi tự động sau Stop/Start EC2, khác biệt GIL `thread` vs `process` và SMT vs Physical Cores); sửa toàn bộ đường dẫn ảnh để `scripts/check_image_links.sh` đạt `0` lỗi.
5. **Kiểm toán tài nguyên AWS, CloudWatch, Chi phí và Ngân sách:** Xác nhận toàn bộ tài nguyên gắn tag `Project=arm-vs-x86`, Security Group không mở `0.0.0.0/0`, `CPUSurplusCreditsCharged = 0.0` trong suốt đợt đo Tuần 4, và tổng ngân sách AWS Academy Learner Lab tiêu thụ sau 4 tuần chỉ ở mức **`$3.6 / $50`** (`7.2%`).
6. **Đối chiếu Worklog với lịch sử Git, thực hiện Demo và dừng an toàn tài nguyên:** Cập nhật `docs/Worklog.md` đối chiếu từng mã công việc với mã commit Git thực tế của hai thành viên, hoàn tất Video Demo và thực hiện `stop-instances` toàn bộ 3 máy EC2 sau nghiệm thu.

---

## 2. PHÂN CÔNG CÔNG VIỆC VÀ TỔNG HỢP THỜI GIAN LÀM VIỆC

### 2.1. Phân công nhiệm vụ Tuần 4

| Thành viên                      | Vai trò chính                                                    |    Mã việc    | Hạng mục phụ trách và hoàn thành                                                                                                                                                                                                                                                                                                                            |
| :------------------------------ | :--------------------------------------------------------------- | :-----------: | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Lê Văn Hoàng** (24110218)     | Hạ tầng AWS, S3, CloudWatch, Chi phí & Quản lý tài nguyên        | `H4.1`–`H4.8` | Kiểm tra phục hồi 3 EC2 & container sau Stop/Start; viết `scripts/verify_s3.sh` đồng bộ và xác nhận `aws s3 ls` toàn bộ bucket; thu thập CloudWatch & CPU Credit đợt đo K4b/K1; cập nhật chi phí K4b & bảng Trade-off trong `docs/pricing.md`; kiểm toán tài nguyên AWS & ngân sách; viết phần Hạ tầng/S3/Chi phí của báo cáo; dừng an toàn 3 EC2 sau Demo. |
| **Võ Đỗ Hoàng Việt** (24110382) | Ứng dụng, Multi-arch `:v2`, Thực nghiệm K4b/K1 & Tương thích ARM | `V4.1`–`V4.8` | Nâng cấp `app/job.py` 2 vCPU (`process`/`thread`) và `scripts/merge_jobs.py`; build & inspect image `arm-vs-x86-app:v2`; thực hiện phép đo K4b (2 vCPU), phép thử GIL và K1 kiểm soát Tuần 4; thu thập `docker stats` ~200% CPU; sửa đường dẫn ảnh đạt 0 lỗi; cập nhật `docs/compatibility-issues.md` và `docs/benchmark-results.md`.                       |
| **Cả hai**                      | Kiểm tra chéo, Báo cáo tổng kết & Video Demo                     |     Chung     | Kiểm tra chéo độ khớp số liệu từ CSV/JSON gốc tới toàn bộ tài liệu; hoàn thiện `report/bao-cao-tuan-4.md`, `README.md`, `docs/Worklog.md` đối chiếu Git; trình bày Video Demo nghiệm thu (≤ 10 phút).                                                                                                                                                       |

### 2.2. Tổng hợp thời gian làm việc toàn khóa (Tuần 1 – Tuần 4)

| Thành viên                  |       Tuần 1 |       Tuần 2 |       Tuần 3 |       Tuần 4 | Tổng toàn khóa |
| :-------------------------- | -----------: | -----------: | -----------: | -----------: | -------------: |
| Lê Văn Hoàng (24110218)     |      8,0 giờ |      9,0 giờ |      8,5 giờ |      8,5 giờ |   **34,0 giờ** |
| Võ Đỗ Hoàng Việt (24110382) |      8,0 giờ |      9,5 giờ |      8,5 giờ |      8,5 giờ |   **34,5 giờ** |
| **Tổng cộng nhóm**          | **16,0 giờ** | **18,5 giờ** | **17,0 giờ** | **17,0 giờ** |   **68,5 giờ** |

Chi tiết nhật ký từng ngày và mã commit Git đối chiếu được ghi nhận đầy đủ trong [docs/Worklog.md](../docs/Worklog.md).

---

## 3. HẠ TẦNG AWS, PHỤC HỒI SAU STOP/START, GIÁM SÁT CLOUDWATCH VÀ ĐỒNG BỘ S3 (LÊ VĂN HOÀNG)

### 3.1. Kiến trúc triển khai và kiểm chứng hành vi phục hồi sau Stop/Start (`H4.1`)

![Sơ đồ kiến trúc tổng thể hệ thống](../docs/image/architecture.png)

Hệ thống giữ nguyên cấu hình đối chứng công bằng đã được xác nhận ở Tuần 3 trong Region `us-east-1`, cùng Availability Zone `us-east-1a`, cùng VPC `vpc-05775a3e7f2a22950` và subnet `subnet-0a74ebb2af6972fa4`:

| Thuộc tính          | `bench-x86` (Target x86)               | `bench-arm` (Target ARM)                    | `bench-loadgen` (Load Generator)       |
| :------------------ | :------------------------------------- | :------------------------------------------ | :------------------------------------- |
| **Instance ID**     | `i-093034d1f131e60e3`                  | `i-0e185a40438c39ac6`                       | `i-0352cc4165d5101be`                  |
| **Instance Type**   | `t3.small` (2 vCPU, 2 GiB)             | `t4g.small` (2 vCPU, 2 GiB)                 | `t3.medium` (2 vCPU, 4 GiB)            |
| **Kiến trúc CPU**   | `x86_64` (Intel Xeon, 1 core / 2 SMT)  | `aarch64` (AWS Graviton2, 2 physical cores) | `x86_64`                               |
| **Private IPv4**    | `172.31.38.242`                        | `172.31.40.168`                             | `172.31.38.82`                         |
| **EBS Volume**      | `20 GiB gp3` (`vol-0e08e15aae07b0d7f`) | `20 GiB gp3` (`vol-0608ed6495302f311`)      | `20 GiB gp3` (`vol-02cd9c83e0c606564`) |
| **CPU Credit Mode** | `Unlimited`                            | `Unlimited`                                 | Mặc định (không dùng đối chứng Credit) |

Khi khởi động lại cả 3 máy EC2 đầu Tuần 4 để thực hiện đợt đo bổ sung, nhóm kiểm tra hành vi phục hồi sau chu kỳ `Stop → Start` (minh chứng lưu tại `evidence/week4/infrastructure/ec2-stop-start-verify.txt`):

- **Mạng nội bộ ổn định:** Cả 3 instance chuyển sang trạng thái `running` (`3/3 checks passed`), giữ nguyên 100% địa chỉ **Private IPv4** (`172.31.38.242`, `172.31.40.168`, `172.31.38.82`), đảm bảo kịch bản benchmark nội bộ từ `bench-loadgen` không bị xáo trộn.
- **Tự động khôi phục dịch vụ container trên cả x86 và ARM:** Dịch vụ `docker.service` được kích hoạt cùng hệ điều hành (`systemctl enable docker`) và container Web API `arm-vs-x86-app` cấu hình `RestartPolicy=unless-stopped` tự động khởi chạy lại ngay khi OS boot xong mà không cần can thiệp thủ công. Lệnh `curl -i http://localhost:8080/health` trả về `HTTP/1.1 200 OK` đồng nhất trên cả `x86_64` (container `6888168d3aec`) và `aarch64` (container `7706d4d532bd`, Python `3.12.16`).

![Ba máy EC2 hoạt động cùng Availability Zone us-east-1a](../evidence/week4/infrastructure/ec2-3-instances-running.png)

![Kiểm chứng container tự phục hồi và phản hồi HTTP 200 trên bench-x86](../evidence/week4/infrastructure/ec2-stop-start-x86.png)

![Kiểm chứng container tự phục hồi và phản hồi HTTP 200 trên bench-arm](../evidence/week4/infrastructure/ec2-stop-start-arm.png)

### 3.2. Đồng bộ đầy đủ dữ liệu lên Amazon S3 và xác nhận bằng `aws s3 ls` (`H4.2`, `H4.6`)

Để khắc phục triệt để tình trạng thiếu log xác nhận S3 ở các tuần trước, Hoàng xây dựng script chuẩn hóa `scripts/verify_s3.sh` lưu trực tiếp trong repository. Script thực hiện đồng bộ toàn bộ minh chứng, dữ liệu kết quả (`results/`), tài liệu kỹ thuật (`docs/`) và báo cáo (`report/`) lên bucket `arm-vs-x86-hoang-189674884472` theo 4 phân vùng rành mạch:

- **Prefix `week1/`:** 24 objects (`3.8 MiB`) – toàn bộ 14 ảnh minh chứng hạ tầng nền tảng Tuần 1, sơ đồ kiến trúc, bộ tài liệu thiết kế ban đầu, `infra/setup.sh` và `bao-cao-tuan-1.md` (xác nhận tại `evidence/week4/s3/s3-ls-week1.txt`).
- **Prefix `week2/`:** 24 objects (`6.1 MiB`) – toàn bộ 21 ảnh triển khai container đa kiến trúc Tuần 2, `docs/results-week2.md` và `bao-cao-tuan-2.md` (xác nhận tại `evidence/week4/s3/s3-ls-week2.txt`).
- **Prefix `week3/`:** 149 objects (`8.0 MiB`) – toàn bộ dữ liệu gốc `results/raw/`, `results/retest/`, bảng tổng hợp `summary/`, `job-x86.json`, `job-arm.json`, toàn bộ thư mục `evidence/week3/`, `benchmark-results.md`, `pricing.md`, `Worklog.md` và `bao-cao-tuan-3.md` (xác nhận tại `evidence/week4/s3/s3-ls-week3.txt`).
- **Prefix `week4/` và tổng kết toàn bộ bucket:** Đồng bộ toàn bộ kết quả K4b 2 vCPU, K1 retest Tuần 4, minh chứng `evidence/week4/`, bộ tài liệu cập nhật cuối kỳ và `bao-cao-tuan-4.md`, xuất danh sách kiểm chứng cuối cùng tại `evidence/week4/s3/s3-ls-week4.txt` (76 objects) và `evidence/week4/s3/s3-ls-all-final.txt` (tổng cộng toàn bucket 276 objects, `22.3 MiB`).

![Cấu trúc các phân vùng lưu trữ theo tuần trên Amazon S3](../evidence/week4/s3/s3-console-prefixes.png)

### 3.3. Giám sát mức sử dụng 2 vCPU (`docker stats`) và CloudWatch / CPU Credit (`H4.3`)

Trong cửa sổ thực nghiệm bổ sung ngày `01/01/2027` (`08:00 – 12:00 UTC`, tức `15:00 – 19:00` giờ Việt Nam), nhóm kết hợp đo tức thời ở tầng container (`docker stats --no-stream`) và thu thập chuỗi thời gian 5 phút từ Amazon CloudWatch (`evidence/week4/benchmark/cloudwatch-week4-metrics.txt`):

1. **Xác nhận khai thác đủ 2 vCPU ở tầng Container:** Khi chạy K4b (`--workers 2 --executor process`), `docker stats` ghi nhận container đạt **`198.37%` CPU** trên `bench-x86` (`18.75 MiB` RAM, 5 PIDs) và **`200.90%` CPU** trên `bench-arm` (`18.46 MiB` RAM, 5 PIDs), chứng minh cả 2 tiến trình worker hoạt động song song toàn tải và không bị khóa bởi Python GIL.
2. **Đối chiếu CloudWatch `CPUUtilization` và `CPUCreditBalance`:**
   - Trên `bench-x86`, đỉnh `CPUUtilization` chu kỳ 5 phút đạt `57.07%` (khung chạy K4b lúc `16:15+07:00`) và `50.67%` (khung chạy K1 lúc `17:25+07:00`); `CPUCreditBalance` tích lũy tăng đều từ `55.43` lên **`112.49` credits**.
   - Trên `bench-arm`, đỉnh `CPUUtilization` chu kỳ 5 phút đạt `32.22%` (khung K4b lúc `16:30+07:00` – trung bình 5 phút thấp hơn x86 vì mỗi lượt K4b trên ARM hoàn tất nhanh gần gấp đôi, chỉ `2.722 s` so với `5.090 s`) và `58.52%` (khung K1 lúc `17:25+07:00`); `CPUCreditBalance` tăng đều từ `55.30` lên **`112.90` credits**.
   - Trên `bench-loadgen` (`t3.medium`), `CPUUtilization` trong đợt phát tải K1 đạt trung bình `49.98% – 77.77%` (cực đại `87.53%`), không xảy ra hiện tượng nghẽn bão hòa 100% ở máy phát tải.
3. **Không phát sinh phí phạt CPU Unlimited:** Toàn bộ các điểm dữ liệu `CPUSurplusCreditBalance` và `CPUSurplusCreditsCharged` trên cả 3 instance trong suốt đợt đo đều bằng **`0.0`**. Đồng thời, việc `CPUCreditBalance` luôn vượt trên `106 credits` trong suốt phiên đo K1 là bằng chứng định lượng khẳng định độ biến thiên `CV` cao của K1 **không bắt nguồn từ hiện tượng cạn CPU Credit**.

![Biểu đồ CloudWatch CPUUtilization và CPUCreditBalance trong khung giờ thực nghiệm Tuần 4](../evidence/week4/benchmark/k4-2vcpu-cloudwatch-cpu.png)

### 3.4. Kiểm toán tổng thể tài nguyên AWS, Bảo mật và Ngân sách (`H4.5`, `H4.8`)

Kết quả rà soát tổng thể tài nguyên bằng AWS CLI (`evidence/week4/infrastructure/aws-resource-audit.txt`) xác nhận:

- **Quản lý Tag & Lưu trữ khối:** Các tài nguyên dự án (EC2, EBS, Security Group, S3, ECR) được gắn tag `Project=arm-vs-x86`. Hệ thống chỉ duy trì đúng 3 volume EBS `gp3` 20 GiB đang gắn trực tiếp (`in-use`) với 3 EC2, không có volume dư thừa (`available`).
- **Bảo toàn ECR Multi-arch Images:** Repository `arm-vs-x86-app` lưu giữ nguyên vẹn cả image gốc `:v1` (`sha256:baf881c8...`, push ngày `18/12/2026`) lẫn image mở rộng `:v2` (`sha256:82840008...`, push ngày `01/01/2027`, được đóng gói multi-arch `application/vnd.docker.distribution.manifest.list.v2+json` từ hai bản build native `:v2-amd64` và `:v2-arm64`).
- **An toàn Security Group:** Cả hai nhóm bảo mật `arm-vs-x86-sg` (`sg-05d322b8d986b1a78`) và `arm-vs-x86-loadgen-sg` (`sg-0015bcceb7ef0ab2b`) hoàn toàn **không có bất kỳ rule nào mở `0.0.0.0/0`**; cổng `8080` chỉ cho phép kết nối nội bộ từ Security Group của máy phát tải và IP `/32` xác thực của hai thành viên, cổng `22` giới hạn theo IP `/32` và Prefix List của EC2 Instance Connect (`pl-0e4bcff02b13bef1e`).
- **Hiệu quả quản lý ngân sách Learner Lab:** Đối chiếu với thời điểm bắt đầu dự án ngày `10/12/2026` (`Used $0 of $50`), tổng chi phí lũy kế đến cuối Tuần 4 chỉ tiêu tốn **`$3.6 / $50`** (tương đương `7.2%` ngân sách được cấp). Ngay sau khi hoàn tất quay Video Demo nghiệm thu, toàn bộ 3 máy EC2 được dừng an toàn (`stopped`) và ghi nhận minh chứng tại `evidence/week4/infrastructure/ec2-stopped-final.txt`.

![Kiểm toán Inbound Rules của Security Group không mở 0.0.0.0/0](../evidence/week4/infrastructure/sg-inbound-audit.png)

![Ngân sách AWS Academy Learner Lab cuối dự án chỉ sử dụng 3.6 USD trên 50 USD](../evidence/week4/infrastructure/budget-end.png)

![Xác nhận toàn bộ 3 máy EC2 đã dừng an toàn về trạng thái Stopped sau khi quay Video Demo](../evidence/week4/infrastructure/ec2-stopped-final.png)

---

## 4. KẾT QUẢ THỰC NGHIỆM BỔ SUNG (K4b 2 vCPU & K1) VÀ TƯƠNG THÍCH ARM (VÕ ĐỖ HOÀNG VIỆT)

### 4.1. Quy trình tự động hóa, Thực nghiệm Processing Job 2 vCPU (K4b) so với 1 vCPU (K4a) và kiểm chứng GIL

Để tận dụng hết 2 vCPU trên cả hai instance theo góp ý của Giảng viên mà vẫn giữ tương thích ngược với K4a Tuần 3, nhóm bổ sung bộ script tự động hóa tái lập (`scripts/build_push_v2.sh`, `scripts/run_k4b.sh`, `scripts/run_k1_week4.sh`, `scripts/check_image_links.sh` bên cạnh `scripts/verify_s3.sh`). Image đa kiến trúc `arm-vs-x86-app:v2` được tổng hợp bằng `docker buildx imagetools create` từ hai nhánh native `:v2-amd64` và `:v2-arm64` (`MediaType: application/vnd.docker.distribution.manifest.list.v2+json`, minh chứng tại `evidence/week4/manifest/ecr-manifest-v2-inspect.txt`).

![Kiểm chứng multi-arch manifest :v2 trên Amazon ECR](../evidence/week4/manifest/ecr-manifest-v2-inspect.jpg)

| Kịch bản          | Lệnh / Endpoint thực thi                                                              |    Image    | Cấu hình & Số lượt đo                                 | Vị trí dữ liệu lưu trữ                                                               |
| :---------------- | :------------------------------------------------------------------------------------ | :---------: | :---------------------------------------------------- | :----------------------------------------------------------------------------------- |
| **K4a (Tuần 3)**  | `job.py --rounds 20 --hash-n 200000 --matrix-size 120`                                |    `:v1`    | 1 tiến trình; 1 warm-up (`0`) + 5 lượt chính (`1..5`) | `results/raw/` (giữ nguyên 100%)                                                     |
| **K4b (Tuần 4)**  | `job.py --rounds 20 --hash-n 200000 --matrix-size 120 --workers 2 --executor process` |    `:v2`    | 2 tiến trình; 1 warm-up (`0`) + 5 lượt chính (`1..5`) | `results/raw-k4-2vcpu/` (12 file `0..5` + 2 file gộp `job-x86.json`, `job-arm.json`) |
| **Đối chứng GIL** | `job.py --rounds 20 --hash-n 200000 --matrix-size 120 --workers 2 --executor thread`  |    `:v2`    | 2 luồng trong cùng 1 tiến trình Python (1 lượt/máy)   | `evidence/week4/benchmark/gil-check-thread-*.json`                                   |
| **Verify 2-vCPU** | `job.py --rounds 60 --hash-n 200000 --matrix-size 120 --workers 2 --executor process` |    `:v2`    | `docker stats --no-stream k4b-stats` (sau `4s`)       | `evidence/week4/benchmark/k4-2vcpu-docker-stats-*.txt`                               |
| **K1 Tuần 4**     | `/health` qua `scripts/run_k1_week4.sh` từ `bench-loadgen`                            | `:v1`/`:v2` | Warm-up 60s + 5 lượt × 60s/máy xen kẽ x86 – ARM       | `results/retest-w4/K1-20270101T101546Z/`                                             |

#### a. Bảng tổng hợp K4b (2 vCPU) đối chiếu K4a (1 vCPU) và phép thử GIL

Đối chiếu trực tiếp từ `results/summary/job-summary.md` (K4a) và `results/summary/job-2vcpu-summary.md` (K4b):

| Chế độ thực thi                                     | Kiến trúc (`Instance`) |    Mean `total_s` ± SD |  CV (%) | Mean `rounds_per_s` | Speedup ($T_{1w}/T_{2w}$) | Hiệu suất song song | Tính đúng đắn (Digest & Checksum)           |
| :-------------------------------------------------- | :--------------------- | ---------------------: | ------: | ------------------: | ------------------------: | ------------------: | :------------------------------------------ |
| **K4a (`--workers 1`)**                             | x86 (`t3.small`)       |      `5.055 ± 0.025 s` | `0.50%` |             `3.956` |                   `1.00×` |            `100.0%` | Khớp chuẩn                                  |
| **K4a (`--workers 1`)**                             | ARM (`t4g.small`)      |      `5.197 ± 0.072 s` | `1.39%` |             `3.849` |                   `1.00×` |            `100.0%` | Khớp chuẩn                                  |
| **K4b (`--workers 2 --executor process`)**          | x86 (`t3.small`)       |  **`5.090 ± 0.050 s`** | `0.98%` |             `3.930` |                   `0.99×` |             `49.7%` | Khớp 100% cả 20 vòng × 5 lượt               |
| **K4b (`--workers 2 --executor process`)**          | ARM (`t4g.small`)      |  **`2.722 ± 0.035 s`** | `1.30%` |         **`7.350`** |               **`1.91×`** |         **`95.5%`** | Khớp 100% cả 20 vòng × 5 lượt               |
| **Đối chứng GIL (`--workers 2 --executor thread`)** | x86 (`t3.small`)       | `5.214 s` (1 lượt thử) |       – |             `3.836` |                   `0.97×` |                   – | Chậm hơn `process` `2.44%`                  |
| **Đối chứng GIL (`--workers 2 --executor thread`)** | ARM (`t4g.small`)      | `6.003 s` (1 lượt thử) |       – |             `3.332` |                   `0.87×` |                   – | Chậm hơn `process` **`2.21×`** (tắc GIL rõ) |

#### b. Chi tiết cả 5 lượt chính thức của K4b (`--workers 2 --executor process`) và thông số `docker stats`

|   Lượt chính thức   |   x86 `total_s` (s) |  x86 `rounds_per_s` |   ARM `total_s` (s) |  ARM `rounds_per_s` | Đối chiếu Digest & Checksum                                                                                                                                  |
| :-----------------: | ------------------: | ------------------: | ------------------: | ------------------: | :----------------------------------------------------------------------------------------------------------------------------------------------------------- |
|     **Lượt 1**      |             `5.131` |             `3.898` |             `2.694` |             `7.423` | Khớp 100%                                                                                                                                                    |
|     **Lượt 2**      |             `5.059` |             `3.953` |             `2.703` |             `7.400` | Khớp 100%                                                                                                                                                    |
|     **Lượt 3**      |             `5.061` |             `3.952` |             `2.716` |             `7.364` | Khớp 100%                                                                                                                                                    |
|     **Lượt 4**      |             `5.042` |             `3.966` |             `2.783` |             `7.187` | Khớp 100%                                                                                                                                                    |
|     **Lượt 5**      |             `5.155` |             `3.880` |             `2.712` |             `7.376` | Khớp 100%                                                                                                                                                    |
| **Trung bình ± SD** | **`5.090 ± 0.050`** | **`3.930 ± 0.038`** | **`2.722 ± 0.035`** | **`7.350 ± 0.094`** | `digest = 9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2`<br>`checksum = e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549` |

Thông số tài nguyên container `k4b-stats` ghi nhận trực tiếp từ `docker stats --no-stream`:

| Kiến trúc (`Instance`)  | Container ID   |       `CPU %` | `MEM USAGE / LIMIT`   | `MEM %` | `NET I/O`   | `BLOCK I/O` | `PIDS` |
| :---------------------- | :------------- | ------------: | :-------------------- | ------: | :---------- | :---------- | -----: |
| `x86_64` (`t3.small`)   | `f1e5195642c9` | **`198.37%`** | `18.75MiB / 1.865GiB` | `0.98%` | `516B / 0B` | `0B / 0B`   |    `5` |
| `aarch64` (`t4g.small`) | `59af949bf470` | **`200.90%`** | `18.46MiB / 1.798GiB` | `1.00%` | `516B / 0B` | `0B / 0B`   |    `5` |

![Kết quả chạy 5 lượt K4b 2 vCPU và phép thử đối chứng GIL trên bench-arm](../evidence/week4/benchmark/k4b-arm-runs-and-gil-check.jpg)

![Kiểm chứng docker stats đạt 198.37% CPU trên bench-x86](../evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.jpg)

![Kiểm chứng docker stats đạt 200.90% CPU trên bench-arm](../evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.jpg)

**Giải thích nguyên nhân kỹ thuật từ thực nghiệm:**

1. **Vì sao phải dùng `ProcessPoolExecutor` (`process`) thay vì `ThreadPoolExecutor` (`thread`):** Trên CPython `3.12`, mặc dù `hashlib.sha256` nhả Global Interpreter Lock (GIL) ở tầng C, hàm `matrix_checksum` là vòng lặp số học Python thuần nên giữ chặt GIL. Phép thử đối chứng `--executor thread` (`evidence/week4/benchmark/gil-check-thread-*.json`) cho thấy dùng 2 thread không những không tăng tốc mà còn chậm hơn đơn luồng (`6.003 s` so với `5.197 s` trên ARM) do chi phí tranh chấp chuyển ngữ cảnh GIL. Chuyển sang `ProcessPoolExecutor` tách 2 không gian tiến trình độc lập GIL giúp giải phóng hoàn toàn 2 vCPU (`~200%` container CPU).
2. **Vì sao K4a đơn luồng x86 nhỉnh hơn nhẹ (`+2.73%`), nhưng sang K4b 2 vCPU (cũng như Web API K2/K3 2 Gunicorn workers) ARM lại bứt phá áp đảo (`nhanh hơn 46.52%`):**
   - Trên **`t4g.small` (AWS Graviton2 – Arm Neoverse N1)**: 2 vCPU là **2 nhân vật lý thật độc lập (physical cores, không dùng SMT)**. Khi tăng từ 1 lên 2 tiến trình, mỗi tiến trình chạy trên một nhân vật lý riêng có đầy đủ khối ALU/FPU và phần cứng SHA-256 riêng, mang lại mức tăng tốc gần tuyến tính (**`1.91×`**, từ `5.197 s` xuống `2.722 s`).
   - Trên **`t3.small` (Intel Xeon Scalable)**: 2 vCPU thực chất là **2 luồng siêu phân luồng (Hyper-Threads / SMT) chia sẻ chung 1 nhân vật lý duy nhất**. Khi chạy 1 tiến trình (K4a), luồng đó độc chiếm toàn bộ nhân vật lý Xeon xung nhịp Turbo cao nên đạt `5.055 s`. Khi chạy đồng thời 2 tiến trình nặng CPU 100% (K4b), hai luồng SMT tranh chấp trực tiếp cùng một cụm tài nguyên thực thi của nhân vật lý đó (dù OS vẫn báo `198.37%` trên 2 logical CPUs), khiến tổng thời gian hoàn thành 20 vòng giữ nguyên ở `5.090 s` (`Speedup = 0.99×`). Hiện tượng này giải thích thống nhất hoàn hảo sự đảo chiều giữa K4a (1 worker) và K2, K3, K4b (2 workers)!

### 4.2. Kết quả phiên đo kiểm soát K1 (`/health`) qua 3 đợt đo và xác lập phạm vi áp dụng

Nhóm thực hiện đúng 1 phiên đo kiểm soát K1 ở Tuần 4 từ `bench-loadgen` (`results/retest-w4/K1-20270101T101546Z/`, tổng hợp tại `results/summary-k1-week4/benchmark-summary.md`, không gộp lẫn với hai đợt Tuần 3):

| Đợt đo K1 (`/health`)     | Kiến trúc         |  `req/s` (Mean ± SD) | CV `req/s` | `p50` (ms) | `p95` (ms) | `p99` (ms) | Tổng request thành công | Error rate |
| :------------------------ | :---------------- | -------------------: | ---------: | ---------: | ---------: | ---------: | ----------------------: | ---------: |
| **K1 ban đầu (Tuần 3)**   | x86 (`t3.small`)  | `1638.816 ± 342.731` |   `20.91%` |    `5.444` |   `27.548` |   `36.574` |               `492,197` |   `0.000%` |
| **K1 ban đầu (Tuần 3)**   | ARM (`t4g.small`) | `2002.348 ± 199.844` |    `9.98%` |    `4.534` |   `26.068` |   `35.782` |               `601,499` |   `0.000%` |
| **K1 retest (Tuần 3)**    | x86 (`t3.small`)  |  `1087.182 ± 66.944` |    `6.16%` |    `5.830` |   `27.758` |   `33.912` |               `326,443` |   `0.000%` |
| **K1 retest (Tuần 3)**    | ARM (`t4g.small`) |  `1159.964 ± 86.933` |    `7.49%` |    `5.074` |   `25.092` |   `32.280` |               `348,432` |   `0.000%` |
| **K1 kiểm soát (Tuần 4)** | x86 (`t3.small`)  | `1503.946 ± 548.343` |   `36.46%` |    `5.776` |   `23.186` |   `30.136` |               `451,726` |   `0.000%` |
| **K1 kiểm soát (Tuần 4)** | ARM (`t4g.small`) | `1945.241 ± 859.019` |   `44.16%` |    `4.466` |   `20.920` |   `28.648` |               `584,156` |   `0.000%` |

**Quyết định kỹ thuật:** Vì dữ liệu CloudWatch đã chứng minh cả hai máy có trên `106 CPU Credits` và không có tiến trình nền, độ biến thiên `CV > 5%` của `/health` là đặc tính cố hữu của endpoint chỉ trả JSON tĩnh vài chục byte (thời gian xử lý sub-millisecond) chạy dưới mô hình Gunicorn sync worker (`--workers 2 --threads 1`) và chịu ảnh hưởng trực tiếp bởi jitter lập lịch mạng ảo hóa ENA/Nitro trên môi trường shared tenancy. Nhóm không chọn lọc bỏ lượt đo (không cherry-picking) và **chính thức xếp K1 ngoài phạm vi so sánh hiệu năng ổn định `CV < 5%`**, chỉ dùng K1 làm bài kiểm tra baseline kết nối HTTP `0%` lỗi.

### 4.3. Tổng hợp khả năng tương thích ARM64 đã kiểm chứng thực tế

Theo tài liệu chuẩn hóa `docs/compatibility-issues.md`, toàn bộ các hạng mục trong phạm vi ứng dụng chuẩn hóa của dự án đều tương thích hoàn toàn giữa `x86_64` và `arm64`, cùng 3 điểm khác biệt kỹ thuật thực tế nhóm đã xử lý:

1. **Tính nhất quán đa kiến trúc (8/8 hạng mục đạt):** Cùng `Dockerfile` trên `python:3.12-slim` build thành công qua `docker buildx` cho `linux/amd64` và `linux/arm64` (cả tag `:v1` và `:v2`); EC2 tự kéo đúng biến thể kiến trúc; đầu ra `/health`, digest SHA-256 của `/hash`, checksum của `/matrix`, kết quả K4a (1 vCPU) và K4b (2 vCPU) khớp tuyệt đối 100% giữa hai kiến trúc; container tự phục hồi sau Stop/Start EC2.
2. **Ba vấn đề / khác biệt thực tế đã gặp và giải quyết:**
   - _OCI Manifest Attestation:_ BuildKit mặc định sinh thêm các entry `unknown/unknown` (attestation manifest) bên cạnh `linux/amd64` và `linux/arm64` khi inspect trên ECR; cần đọc đúng trường `Platform` để đối chiếu digest thực thi.
   - _Biên dịch công cụ benchmark native:_ Gói `wrk` không có sẵn bản đóng gói đồng nhất trên repository mặc định của Amazon Linux 2023 nên cần biên dịch trực tiếp từ mã nguồn (`gcc`, `make`, `perl`) theo đúng kiến trúc máy chạy.
   - _Khác biệt mở rộng đa tiến trình (Physical Cores vs SMT & Python GIL):_ Cần sử dụng đa tiến trình (`Gunicorn workers` / `ProcessPoolExecutor`) thay vì đa luồng (`threading`) để vượt GIL và khai thác lợi thế 2 nhân vật lý thật trên Graviton2 `t4g.small`.
3. **Giới hạn phạm vi:** Dự án chưa kiểm thử các thư viện phụ thuộc mã biên dịch C/C++/Rust hoặc tập lệnh SIMD chuyên biệt (`AVX-512` / `NEON`) ngoài thư viện chuẩn Python và Flask/Gunicorn, nên không suy rộng kết luận tương thích sang các hệ thống native đặc thù chưa đo.

---

## 5. TỔNG HỢP HIỆU QUẢ CHI PHÍ VÀ KHUYẾN NGHỊ LỰA CHỌN KIẾN TRÚC (LÊ VĂN HOÀNG)

Dựa trên đơn giá On-Demand tại `us-east-1` kết hợp một ổ đĩa `20 GiB EBS gp3` cho mỗi máy đích (`$0.022992/giờ` cho `t3.small` x86 và `$0.018992/giờ` cho `t4g.small` ARM – chi tiết tại [docs/pricing.md](../docs/pricing.md)), bức tranh tổng thể về Hiệu năng – Độ ổn định – Chi phí của toàn bộ đề tài được đúc kết trong bảng sau:

| Kịch bản              | Mô hình chạy                |        Kết quả x86 (`t3.small`) |       Kết quả ARM (`t4g.small`) | Chênh lệch Hiệu năng                          |   Chi phí đơn vị x86 |      Chi phí đơn vị ARM |        Tiết kiệm chi phí trên ARM         |
| :-------------------- | :-------------------------- | ------------------------------: | ------------------------------: | :-------------------------------------------- | -------------------: | ----------------------: | :---------------------------------------: |
| **K1 (`/health`)**    | Gunicorn 2w (`:v1`)         | `1503.9 req/s` _(W4, CV 36.5%)_ | `1945.2 req/s` _(W4, CV 44.2%)_ | Ngoài phạm vi `CV < 5%` (`0%` lỗi)            |          _Tham khảo_ |             _Tham khảo_ |         _Ngoài phạm vi kết luận_          |
| **K2 (`/hash`)**      | Gunicorn 2w (`:v1`)         |      `6.141 req/s` _(CV 0.60%)_ |     `13.261 req/s` _(CV 0.44%)_ | **ARM +115.92%**                              | `$1.039994 / 1M req` |    `$0.397820 / 1M req` |                **-61.75%**                |
| **K3 (`/matrix`)**    | Gunicorn 2w (`:v1`)         |      `9.700 req/s` _(CV 0.91%)_ |     `16.102 req/s` _(CV 0.71%)_ | **ARM +65.99%**                               | `$0.658413 / 1M req` |    `$0.327630 / 1M req` |                **-50.24%**                |
| **K4a (`job.py` 1w)** | 1 process (`:v1`, 1 vCPU)   |      `5.055 s/job` _(CV 0.50%)_ |      `5.197 s/job` _(CV 1.39%)_ | **x86 nhanh hơn 2.73%**                       |  `$0.00003228 / job` |     `$0.00002742 / job` |                **-15.08%**                |
| **K4b (`job.py` 2w)** | 2 processes (`:v2`, 2 vCPU) |      `5.090 s/job` _(CV 0.98%)_ |  **`2.722 s/job`** _(CV 1.30%)_ | **ARM nhanh hơn 46.52%** _(+87.02% rounds/s)_ |  `$0.00003251 / job` | **`$0.00001436 / job`** | **-55.83%** _(và -47.62% so với K4a ARM)_ |

**Kết luận tổng quát của đề tài:**

- **Không có kiến trúc nào luôn nhanh hơn trong mọi hoàn cảnh, nhưng kiến trúc phần cứng quyết định khả năng mở rộng trên cùng số vCPU:** Khi chạy đơn luồng thuần túy (K4a), nhân Intel Xeon xung nhịp cao trên `t3.small` hoàn thành nhanh hơn nhẹ (`2.73%`), dù `t4g.small` vẫn có chi phí/job thấp hơn (`15.08%`) nhờ giá thuê rẻ hơn. Ngược lại, ngay khi ứng dụng được thiết kế chạy đa tiến trình tận dụng đủ 2 vCPU (Web API K2, K3 và Batch Job K4b), **2 nhân vật lý thật của Graviton2 `t4g.small`** vượt xa **1 nhân vật lý / 2 luồng SMT của `t3.small`**, mang lại lợi thế kép giúp giảm từ **50.24% đến 61.75%** chi phí trên mỗi đơn vị tác vụ.
- **Bài học tối ưu chi phí đám mây (FinOps):** Trên Cloud, người dùng trả tiền theo kích thước instance đã cấp phát (2 vCPU) chứ không trả theo số nhân thực tế ứng dụng dùng. Việc nâng cấp `job.py` từ đơn luồng (K4a) sang đa tiến trình 2 worker (K4b) giúp giảm gần một nửa chi phí mỗi job trên `t4g.small` (`$27.42` xuống `$14.36` cho 1 triệu job) mà không tốn thêm bất kỳ chi phí hạ tầng nào.

---

## 6. VIDEO DEMO NGHIỆM THU ĐỀ TÀI (≤ 10 PHÚT)

- **Liên kết Video Demo nghiệm thu:** https://drive.google.com/file/d/1sjCJUL4wWoBph4wR7_y_jD5Rx7cojwvN/view?usp=sharing
- **Người thực hiện trình bày:** Lê Văn Hoàng (24110218) và Võ Đỗ Hoàng Việt (24110382) trực tiếp thuyết trình và thao tác liền mạch trên môi trường AWS thực tế, gói gọn trong giới hạn `≤ 10 phút` và kết thúc bằng thao tác dừng toàn bộ 3 máy EC2 ngay trên màn hình.

### Cấu trúc các phần chính trong Video Demo

| Phần & Mốc kế hoạch | Người trình bày | Nội dung chính & Thao tác minh chứng trực tiếp trên màn hình |
| :--- | :--- | :--- |
| **Phần 1 (`0:00 – 1:00`)**<br>Giới thiệu đề tài & Kiến trúc tổng thể | **Lê Văn Hoàng** | Giới thiệu mục tiêu đề tài và sơ đồ kiến trúc `docs/image/architecture.png`: thiết lập đối chứng công bằng giữa `bench-x86` (`t3.small`, `x86_64`) và `bench-arm` (`t4g.small`, `ARM64` Graviton2) có cùng 2 vCPU, 2 GiB RAM, 20 GiB EBS `gp3`, chế độ CPU Credit `Unlimited` trong cùng Availability Zone `us-east-1a`, tách riêng máy phát tải `bench-loadgen` (`t3.medium`) gửi tải qua mạng nội bộ Private IP. |
| **Phần 2 (`1:00 – 2:45`)**<br>Hạ tầng AWS, Bảo mật, ECR, S3 & CloudWatch | **Lê Văn Hoàng** | Trình chiếu trực tiếp trên AWS Console 3 máy EC2 đang hoạt động (`Running`, `3/3 checks passed`), xác nhận giữ nguyên Private IP và dịch vụ container tự động phục hồi sau chu kỳ Stop/Start (`RestartPolicy=unless-stopped`); kiểm tra Security Group `arm-vs-x86-sg` không mở `0.0.0.0/0`; đối chiếu Amazon ECR bảo toàn cả hai tag multi-arch `:v1` và `:v2`; kiểm tra cấu trúc đồng bộ 4 tuần (`week1/`–`week4/`) trên Amazon S3 qua `scripts/verify_s3.sh`; trình chiếu biểu đồ CloudWatch xác nhận `CPUCreditBalance > 106 credits` và `CPUSurplusCreditsCharged = 0.0`. |
| **Phần 3 (`2:45 – 4:45`)**<br>Multi-arch Container & Tính đúng đắn trên hai kiến trúc | **Võ Đỗ Hoàng Việt** | Đối chiếu kết quả `docker buildx imagetools inspect` của image `:v2` chứa đồng thời hai nền tảng `linux/amd64` và `linux/arm64`; chia đôi màn hình hai cửa sổ terminal trực tiếp trên `bench-x86` (`uname -m` → `x86_64`) và `bench-arm` (`uname -m` → `aarch64`), gọi trực tiếp 3 endpoint `/health`, `/hash?n=200000`, `/matrix?size=120` chứng minh cả hai phản hồi HTTP 200 với chuỗi mã băm SHA-256 `digest` (`9253e70a...`) và giá trị `checksum` (`e3bf177c...`) trùng khớp tuyệt đối 100% đến từng ký tự. |
| **Phần 4 (`4:45 – 6:45`)**<br>Demo trực tiếp Processing Job 1 vCPU vs 2 vCPU, `docker stats` & `wrk` | **Võ Đỗ Hoàng Việt** | Chạy trực tiếp `job.py --rounds 20` trên hai terminal chia đôi để đối chiếu tức thời giữa chế độ đơn luồng `--workers 1` (K4a: cả hai máy mất ~5.1–5.3 giây, x86 nhỉnh hơn nhẹ ~2.7%) và chế độ đa tiến trình `--workers 2 --executor process` vượt Python GIL (K4b: ARM bứt phá giảm còn ~2.6–2.7 giây, tăng tốc `1.91×`, trong khi x86 giữ nguyên ~5.1 giây); lấy mẫu trực tiếp `docker stats --no-stream` xác nhận container trên cả hai máy đều sử dụng xấp xỉ `200%` CPU; chuyển sang `bench-loadgen` chạy thử nghiệm phát tải tự động `wrk` qua Private IP với phân vị độ trễ ổn định và `0%` lỗi. |
| **Phần 5 (`6:45 – 8:45`)**<br>Tổng kết Hiệu năng, Tương thích ARM, Chi phí & Dừng tài nguyên | **Võ Đỗ Hoàng Việt** *(6:45–7:45)*<br>**Lê Văn Hoàng** *(7:45–8:45)* | • **Việt:** Tổng kết bảng hiệu năng K1–K4b, giải thích bản chất kiến trúc 2 nhân vật lý thật trên Graviton2 `t4g.small` so với 1 nhân vật lý / 2 luồng Hyper-Threading (SMT) trên `t3.small`, xác lập giới hạn phạm vi `CV > 5%` của K1 (`/health`) và tổng hợp 8/8 hạng mục tương thích ARM64 đã kiểm chứng.<br>• **Hoàng:** Tổng kết hiệu quả chi phí từ `docs/pricing.md` (ARM tiết kiệm `61.75%` ở K2, `50.24%` ở K3, `15.08%` ở K4a và `55.83%` mỗi job ở K4b), nêu khuyến nghị lựa chọn kiến trúc theo từng loại tải, đối chiếu tổng ngân sách AWS Learner Lab cuối dự án (`Used $3.6 of $50`) và trực tiếp thực hiện **Stop** toàn bộ 3 máy EC2 trên AWS Console để đóng hạ tầng an toàn. |

---

## 7. KHAI BÁO SỬ DỤNG AI

| Thành viên                      | Công cụ AI đã sử dụng                | Mục đích hỗ trợ                                                                                                                                                                                                      | Phạm vi tự thực hiện và kiểm chứng của sinh viên                                                                                                                                                |
| :------------------------------ | :----------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Lê Văn Hoàng** (24110218)     | ChatGPT, Google Gemini (Antigravity) | Hỗ trợ rà soát kịch bản lệnh AWS CLI (`aws s3 ls`, `aws cloudwatch get-metric-statistics`, `aws ec2 describe-instances`), kiểm tra công thức quy đổi chi phí trong `docs/pricing.md` và chuẩn hóa trình bày báo cáo. | Tự vận hành môi trường AWS Learner Lab, thực thi đồng bộ S3, kiểm chứng phục hồi Stop/Start EC2, thu thập dữ liệu CloudWatch/audit tài nguyên thực tế và kiểm tra chéo toàn bộ số liệu chi phí. |
| **Võ Đỗ Hoàng Việt** (24110382) | ChatGPT                              | Hỗ trợ rà soát lệnh Git/PowerShell, cấu trúc đa tiến trình `ProcessPoolExecutor` / `ThreadPoolExecutor` trong `app/job.py`, script tự động hóa và biên tập báo cáo.                                                  | Tự build/inspect image multi-arch `:v2` trên AWS, trực tiếp chạy toàn bộ các đợt đo K4b (2 vCPU), phép thử GIL, K1 Tuần 4, kiểm tra log/JSON gốc và xác nhận `check_image_links.sh` 0 lỗi.      |

**Cam kết trung thực học thuật:** Toàn bộ số liệu benchmark (`K1`–`K4b`), chuỗi hash digest/checksum, thông số `docker stats`, chuỗi dữ liệu CloudWatch, danh sách tệp S3, trạng thái tài nguyên AWS và mã commit Git đều được thu thập trực tiếp từ môi trường thực nghiệm AWS của nhóm và lưu trữ nguyên bản trong repository. Công cụ AI tuyệt đối không tự sinh bất kỳ số liệu thực nghiệm nào.

---

## 8. DANH MỤC TÀI LIỆU VÀ MINH CHỨNG NGHIỆM THU TRONG REPOSITORY

- **Video Demo nghiệm thu (≤ 10 phút):** [Google Drive – Video Demo nhóm Hoàng & Việt](https://drive.google.com/file/d/1sjCJUL4wWoBph4wR7_y_jD5Rx7cojwvN/view?usp=sharing)
- **Báo cáo qua 4 tuần:** [Tuần 1](bao-cao-tuan-1.md) · [Tuần 2](bao-cao-tuan-2.md) · [Tuần 3](bao-cao-tuan-3.md) · [Tuần 4 (Nghiệm thu)](bao-cao-tuan-4.md)
- **Tài liệu kỹ thuật cốt lõi:** [benchmark-results.md](../docs/benchmark-results.md) · [compatibility-issues.md](../docs/compatibility-issues.md) · [pricing.md](../docs/pricing.md) · [Worklog.md](../docs/Worklog.md)
- **Mã nguồn & Script tự động:** `app/app.py`, `app/compute.py`, `app/job.py` (hỗ trợ 1–8 workers, `process`/`thread`), `scripts/verify_s3.sh`, `scripts/merge_jobs.py`, `scripts/check_image_links.sh`
- **Dữ liệu gốc Tuần 3 (bảo toàn 100%):** `results/raw/`, `results/retest/`, `results/summary/benchmark-summary.md`, `results/summary/job-summary.md`
- **Dữ liệu mở rộng Tuần 4:** `results/raw-k4-2vcpu/`, `results/summary/job-2vcpu-summary.md`, `results/retest-w4/`, `results/summary-k1-week4/`
- **Minh chứng Tuần 4 (`evidence/week4/`):**
  - _S3:_ `evidence/week4/s3/s3-ls-week1.txt`, `evidence/week4/s3/s3-ls-week2.txt`, `evidence/week4/s3/s3-ls-week3.txt`, `evidence/week4/s3/s3-ls-week4.txt`, `evidence/week4/s3/s3-ls-all-final.txt`, `evidence/week4/s3/s3-console-prefixes.png`
  - _Hạ tầng & Ngân sách:_ `evidence/week4/infrastructure/ec2-stop-start-verify.txt`, `evidence/week4/infrastructure/aws-resource-audit.txt`, `evidence/week4/infrastructure/ec2-stopped-final.txt`, `evidence/week4/infrastructure/ec2-3-instances-running.png`, `evidence/week4/infrastructure/ec2-stop-start-x86.png`, `evidence/week4/infrastructure/ec2-stop-start-arm.png`, `evidence/week4/infrastructure/sg-inbound-audit.png`, `evidence/week4/infrastructure/budget-end.png`, `evidence/week4/infrastructure/ec2-stopped-final.png`
  - _Benchmark, Manifest & Verify:_ `evidence/week4/benchmark/k4-2vcpu-docker-stats-x86.txt`, `evidence/week4/benchmark/k4-2vcpu-docker-stats-arm.txt`, `evidence/week4/benchmark/cloudwatch-week4-metrics.txt`, `evidence/week4/benchmark/k4-2vcpu-cloudwatch-cpu.png`, `evidence/week4/manifest/ecr-manifest-v2-inspect.txt`, `evidence/week4/verify/check-image-links-output.txt`
