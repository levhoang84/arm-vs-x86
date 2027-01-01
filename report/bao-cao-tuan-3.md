# BÁO CÁO TIẾN ĐỘ TUẦN 3 – SO SÁNH X86 VÀ ARM (AWS GRAVITON)

**Đề tài:** Comparing x86 and ARM (Graviton t4g) for Web Applications and Data Processing  
**Môn học:** Cloud Computing – Đợt 2 – HK1 2026–2027  
**Nhóm:** Networking & Compute  
**Thành viên:** Lê Văn Hoàng - 24110218 và Võ Đỗ Hoàng Việt - 24110382  
**Giảng viên hướng dẫn:** Huỳnh Xuân Phụng  
**Region triển khai:** `us-east-1`  
**Thời gian báo cáo:** Tuần 3  
**Repository:** [levhoang84/arm-vs-x86](https://github.com/levhoang84/arm-vs-x86)  
**Báo cáo:** `report/bao-cao-tuan-3.md`

---

## 1. MỤC TIÊU VÀ KẾT QUẢ ĐẠT ĐƯỢC TRONG TUẦN 3

Theo kế hoạch chuyển tiếp từ Tuần 2, Tuần 3 tập trung hoàn thiện minh chứng kỹ thuật (image manifest, Processing Job), triển khai máy phát tải riêng `bench-loadgen`, chạy benchmark định lượng có kiểm soát giữa `t3.small` (`x86_64`) và `t4g.small` (`ARM64`/Graviton2) và phân tích hiệu năng/chi phí.

### 1.1. Các kết quả đã ghi nhận

- Xác nhận ba máy EC2 (`bench-x86`, `bench-arm`, `bench-loadgen`) chạy trong Region `us-east-1`, cùng Availability Zone `us-east-1a`, trạng thái `Running` và `3/3 checks passed`.
- Xác nhận hai máy benchmark dùng cùng hệ điều hành Amazon Linux 2023, cùng image ứng dụng `arm-vs-x86-app:v1` đa kiến trúc (`linux/amd64` và `linux/arm64`); image được giữ cố định trong các lượt đo.
- Xác nhận cấu hình hai máy đích: `t3.small` và `t4g.small`, mỗi máy có EBS `20 GiB gp3`; CPU Credit Specification của cả hai là `Unlimited`.
- Lưu minh chứng ECR manifest và Processing Job trên hai kiến trúc; kết quả job được tổng hợp ở K4.
- Hoàn thiện quy trình benchmark K1–K3, có 5 lượt cho mỗi kiến trúc; K1 ban đầu được giữ riêng và có thêm đợt K1 retest để đánh giá độ ổn định. K2 và K3 đều có `0` lỗi HTTP/socket.
- Kết quả K1 ban đầu cho thấy ARM cao hơn khoảng `22.18%`, nhưng CV lớn; K1 retest cho thấy ARM cao hơn khoảng `6.70%`, song CV của cả hai máy vẫn trên ngưỡng `5%`. Vì vậy K1 chỉ được xem là kết quả tham khảo, chưa đủ cơ sở kết luận chắc chắn.
- K2 (`/hash?n=200000`) cho thấy `t4g.small` đạt `13.261 req/s`, so với `6.141 req/s` của `t3.small` (ARM cao hơn `115.92%`); CV lần lượt `0.44%` và `0.60%`, digest đầu ra khớp.
- K3 (`/matrix?size=120`) cho thấy ARM đạt `16.102 req/s`, so với `9.700 req/s` của x86 (cao hơn `65.99%`); CV hai máy dưới `1%`.
- K4 (Processing Job) hoàn thành trên cả hai kiến trúc; checksum khớp. X86 hoàn thành nhanh hơn khoảng `2.73%`, trong khi chi phí ước tính mỗi job của ARM thấp hơn khoảng `15.08%`.
- Hoàng hoàn tất đối chiếu hạ tầng, cấu hình EBS/CPU Credit, CloudWatch và chi phí; trong cửa sổ CloudWatch H12 được truy vấn, hai chỉ số CPU surplus của cả hai máy benchmark đều bằng `0.0`.
- Đã upload `docs/benchmark-results.md` và `docs/pricing.md` lên S3 prefix `week3/docs/`. Không kết luận toàn bộ thư mục evidence đã được upload nếu chưa có xác nhận tương ứng.

### 1.2. Các hạng mục cần rà soát trước khi nộp

- Điền thời lượng làm việc thực tế của từng thành viên theo `docs/Worklog.md`; không ước lượng hoặc tự điền số giờ khi chưa có ghi nhận.
- Kiểm tra lần cuối các liên kết ảnh trong tài liệu bằng `check_image_links.sh` (nếu script có trong repository).
- Xác nhận các file minh chứng cần nộp đã được commit/push đúng nhánh và đồng bộ lên S3 nếu giảng viên yêu cầu. Hiện đã xác nhận upload hai tài liệu `docs/benchmark-results.md` và `docs/pricing.md` vào `week3/docs/`.
- Rà soát nội dung khai báo AI ở Mục 6 để phản ánh đúng công cụ mỗi thành viên thực tế đã sử dụng.

---

## 2. BẢNG TỔNG HỢP PHÂN CÔNG VÀ THỜI GIAN LÀM VIỆC

### 2.1. Phân công nhiệm vụ

| Thành viên       | Vai trò                       | Nhiệm vụ chính trong Tuần 3                                                                                                                                    | Kết quả hiện có                                                                                                                                        |
| :--------------- | :---------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Lê Văn Hoàng     | Hạ tầng, giám sát và S3       | Xác nhận cấu hình EC2/AMI/AZ/subnet/EBS/IAM và CPU Credit; theo dõi CloudWatch; kiểm tra tài nguyên/chi phí; quản lý Security Group và đồng bộ tài liệu lên S3 | Đã xác nhận 3 EC2 cùng AZ; hai máy benchmark dùng EBS gp3 20 GiB và CPU Credit `Unlimited`; đã lưu H11/H12 và upload hai tài liệu lên S3 `week3/docs/` |
| Võ Đỗ Hoàng Việt | Ứng dụng, script và benchmark | Kiểm tra manifest ECR; chạy Processing Job; hoàn thiện `benchmark/run.sh`, `benchmark/report.lua`; đo và lọc dữ liệu K1–K3; tổng hợp phân tích hiệu năng       | Đã hoàn tất manifest, Processing Job, script benchmark và dữ liệu K1–K3; K4 đã được tổng hợp, có bảng kết quả trong báo cáo                            |
| Cả hai           | Phối hợp và kiểm tra chéo     | Đối chiếu dữ liệu K1–K4, điều kiện hạ tầng, CloudWatch, chi phí và hoàn thiện báo cáo                                                                          | Đã tổng hợp K1–K4; các số liệu và giới hạn đo được trình bày tại Mục 4; thời lượng Worklog cần đối chiếu bản ghi thực tế                               |

### 2.2. Tổng hợp thời gian làm việc

| Thành viên       | Thời lượng dự kiến theo phân công | Thời lượng thực tế | Trạng thái  |
| :--------------- | --------------------------------: | -----------------: | :---------- |
| Lê Văn Hoàng     |                             8 giờ |            8,5 giờ | Đã xác nhận |
| Võ Đỗ Hoàng Việt |                             8 giờ |            8,5 giờ | Đã xác nhận |
| **Tổng cộng**    |                        **16 giờ** |         **17 giờ** |             |

### 2.3. Nhật ký công việc (Worklog)

| Ngày       | Thành viên | Công việc đã thực hiện                                                                               | Kết quả / minh chứng                                                                                      | Thời gian thực tế |
| ---------- | ---------- | ---------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------- |
| 23/12/2026 | Hoàng      | Bắt đầu các hạng mục hạ tầng H1–H4; chuẩn bị máy phát tải và điều kiện kết nối benchmark.            | Cấu hình EC2, subnet/AZ, Security Group và máy phát tải.                                                  | 2 giờ             |
| 23/12/2026 | Việt       | Thực hiện các hạng mục image/benchmark theo phân công; chuẩn bị công cụ chạy và thu thập số liệu.    | Manifest, script benchmark và các kết quả liên quan (đối chiếu commit/file theo ngày).                    | 2 giờ             |
| 24/12/2026 | Hoàng      | Hoàn thiện summarize.py; chạy K3; thực hiện K1 retest; tổng hợp kết quả benchmark.                   | `3f19557`; `results/raw/K3-20261224T152404Z/`; `results/retest/K1-20261224T180241Z/`; `results/summary/`. | 3 giờ             |
| 24/12/2026 | Việt       | Chạy/hoàn thiện các lượt K1, K2 và phần benchmark/Processing Job theo phân công.                     | Raw results K1/K2; kết quả K4 và tài liệu phân tích tương ứng.                                            | 3 giờ             |
| 25/12/2026 | Hoàng      | Kiểm tra cấu hình EBS/EC2, CPU Credit; thu thập H11/H12; cập nhật pricing và upload tài liệu lên S3. | Evidence H8–H12; `docs/pricing.md`; S3 `week3/docs/`.                                                     | 2,5 giờ           |
| 25/12/2026 | Việt       | Rà soát kết quả benchmark và hoàn thiện phần phân tích/báo cáo được giao.                            | `docs/benchmark-results.md`; báo cáo tuần 3 và các file kết quả liên quan.                                | 2,5 giờ           |
| 25/12/2026 | Cả hai     | Đối chiếu báo cáo, Worklog và evidence trước khi nộp.                                                | `report/bao-cao-tuan-3.md`; `docs/Worklog.md`.                                                            | 1 giờ             |

## 3. CHI TIẾT CÔNG VIỆC VÀ KẾT QUẢ THEO THÀNH VIÊN

### 3.1. Lê Văn Hoàng – Hạ tầng, mạng, giám sát CloudWatch và lưu trữ S3

#### a. Cấu hình đối chứng ba máy EC2 và môi trường mạng

Ba máy EC2 được triển khai trong Region `us-east-1`, cùng Availability Zone `us-east-1a`, cùng VPC và subnet để giảm khác biệt do vị trí mạng. Hai máy `bench-x86` và `bench-arm` là máy đích benchmark; `bench-loadgen` phát tải. Request benchmark sử dụng Private IPv4 trong mạng nội bộ. Public IPv4 chỉ phục vụ thao tác quản trị từ bên ngoài và không cần đưa vào báo cáo.

| Thuộc tính        | `bench-x86`                | `bench-arm`                | `bench-loadgen`                        |
| :---------------- | :------------------------- | :------------------------- | :------------------------------------- |
| Vai trò           | Target x86                 | Target ARM                 | Load generator                         |
| Instance type     | `t3.small`                 | `t4g.small`                | `t3.medium`                            |
| Instance ID       | `i-093034d1f131e60e3`      | `i-0e185a40438c39ac6`      | `i-0352cc4165d5101be`                  |
| Private IPv4      | `172.31.38.242`            | `172.31.40.168`            | `172.31.38.82`                         |
| Availability Zone | `us-east-1a`               | `us-east-1a`               | `us-east-1a`                           |
| Subnet            | `subnet-0a74ebb2af6972fa4` | `subnet-0a74ebb2af6972fa4` | `subnet-0a74ebb2af6972fa4`             |
| VPC               | `vpc-05775a3e7f2a22950`    | `vpc-05775a3e7f2a22950`    | `vpc-05775a3e7f2a22950`                |
| Kiến trúc runtime | `x86_64`                   | `aarch64`                  | `x86_64`                               |
| AMI ID            | `ami-00f520ee0512d18fc`    | `ami-0b9649a2b81396507`    | Không đưa vào đối chiếu                |
| EBS               | `20 GiB gp3`               | `20 GiB gp3`               | Không dùng làm máy đích so sánh        |
| CPU Credit spec   | `Unlimited`                | `Unlimited`                | Không sử dụng làm đối chứng CPU Credit |
| Instance profile  | `LabInstanceProfile`       | `LabInstanceProfile`       | `LabInstanceProfile`                   |

Cả ba instance được xác nhận ở trạng thái `Running`, `3/3 checks passed`. Hai máy benchmark dùng cùng cấu hình dung lượng EBS `20 GiB gp3`; CPU Credit Specification của `t3.small` và `t4g.small` đều là `Unlimited`. Vì mục tiêu là so sánh hai máy đích nên không suy rộng kết luận CPU Credit của hai máy này sang `bench-loadgen`.

Minh chứng cấu hình được lưu tại `evidence/week3/infrastructure/`, gồm các file H8 về EC2/EBS và H9 về CPU Credit. Ảnh tổng quan ba instance cùng AZ được lưu tại `evidence/week3/infrastructure/2026-12-23_H1-ec2-instances.png`.

Security Group `arm-vs-x86-loadgen-sg` chỉ mở SSH cho nguồn quản trị được cho phép và EC2 Instance Connect prefix list. Rule tạm `Viet-temp` được sử dụng để truyền file đã được gỡ bỏ sau khi hoàn tất. Lưu lượng benchmark giữa load generator và hai target sử dụng Private IPv4.

#### b. Theo dõi CloudWatch và CPU Credit

Hoàng thực hiện đối chiếu các chỉ số CloudWatch liên quan đến CPU và mạng trong thời gian dự án. Do Learner Lab có giới hạn quyền IAM, thao tác `cloudwatch:ListMetrics` bị explicit deny bởi policy `voc-cancel-cred`; báo cáo không sử dụng cách vượt quyền. Các dữ liệu có thể truy vấn được lưu lại thành JSON trong `evidence/week3/infrastructure/`.

- **H11 – Load generator:** CPUUtilization ghi nhận các giá trị trung bình theo datapoint 5 phút trong khoảng `20.07%–47.67%`; NetworkIn khoảng `12.3–33.95 MB/5 phút`; NetworkOut khoảng `9.27–25.47 MB/5 phút`. Các số liệu này không cho thấy CPU load generator bị bão hòa kéo dài. Tuy nhiên, dữ liệu gộp 5 phút không loại trừ được các spike ngắn.
- **H12 – CPU surplus credit:** truy vấn hai metric `CPUSurplusCreditBalance` và `CPUSurplusCreditsCharged` trong khoảng `2026-12-24T00:00Z–2026-12-25T00:00Z`, chu kỳ 5 phút. Các datapoint của cả `bench-x86` và `bench-arm` đều bằng `0.0`.
- **Diễn giải:** kết quả H12 cho thấy không ghi nhận CPU surplus credit bị tính phí trong cửa sổ thời gian đã truy vấn. Đây không phải hóa đơn AWS và không chứng minh tổng chi phí EC2/S3/EBS bằng 0.

Các file minh chứng H12:

- `evidence/week3/infrastructure/2026-12-25_H12-x86-CPUSurplusCreditBalance.json`
- `evidence/week3/infrastructure/2026-12-25_H12-x86-CPUSurplusCreditsCharged.json`
- `evidence/week3/infrastructure/2026-12-25_H12-arm-CPUSurplusCreditBalance.json`
- `evidence/week3/infrastructure/2026-12-25_H12-arm-CPUSurplusCreditsCharged.json`
- `evidence/week3/infrastructure/2026-12-25_H12-cpu-surplus-summary.md`

#### c. S3 và quản lý tài nguyên

- **Bucket S3:** `arm-vs-x86-hoang-189674884472`.
- **Đã xác nhận upload:** `docs/benchmark-results.md` lên `week3/docs/benchmark-results.md` và `docs/pricing.md` lên `week3/docs/pricing.md`.
- **Phạm vi xác nhận:** mới xác nhận hai tài liệu nêu trên; không ghi rằng toàn bộ repository hoặc `evidence/week3/` đã được upload nếu chưa có output kiểm tra tương ứng.
- **Budget/Learner Lab:** theo dõi mức sử dụng tài nguyên trong giới hạn lab; kết thúc phiên bằng `End Lab` sau khi đã đồng bộ dữ liệu cần thiết.

### 3.2. Võ Đỗ Hoàng Việt – Image manifest, Processing Job và Benchmark Web API

#### a. Xác nhận Docker image đa kiến trúc

- **Image URI cố định:** `189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1` (không build lại trong suốt quá trình đo).
- **Nền tảng hỗ trợ:** `linux/amd64` và `linux/arm64`.
- **Minh chứng:** `evidence/week3/manifest/ecr-manifest-inspect.txt` và `evidence/week3/manifest/ecr-manifest-inspect.jpg`.

![Kiểm tra ECR manifest multi-arch](../evidence/week3/manifest/ecr-manifest-inspect.jpg)

- **Runtime kiểm tra từ ứng dụng:** Flask + Gunicorn (`2` workers, cổng `8080:8080`), Python `3.12.16` trên cả hai kiến trúc.

#### b. Script và quy trình benchmark

- **`benchmark/run.sh`:** Điều phối chạy xen kẽ `x86` rồi `arm` (không đo đồng thời), warm-up `30s` trước mỗi máy, lưu kết quả kiểm tra `/health`, `/hash`, `/matrix`, log thô `wrk` của từng lượt (`x86-run1..5.txt`, `arm-run1..5.txt`, `warmup-*.txt`) và tổng hợp CSV.
- **`benchmark/report.lua`:** Xuất các chỉ số chuẩn `req_s`, `mean_ms`, `p50_ms`, `p95_ms`, `p99_ms`, `requests`, `success_requests`, `http_errors`, `socket_errors` (file bổ sung bắt buộc vì `run.sh` gọi script này).

| Kịch bản | Endpoint / Tác vụ                                      | Tham số đo                     | Warm-up              | Thời gian/lượt     | Số lượt/máy |
| :------- | :----------------------------------------------------- | :----------------------------- | :------------------- | :----------------- | :---------- |
| **K1**   | `/health`                                              | `wrk -t2 -c20 -d60s --latency` | `30s`                | `60s`              | `5`         |
| **K2**   | `/hash?n=200000`                                       | `wrk -t2 -c8 -d60s --latency`  | `30s`                | `60s`              | `5`         |
| **K3**   | `/matrix?size=120`                                     | `wrk -t2 -c8 -d60s --latency`  | `30s`                | `60s`              | `5`         |
| **K4**   | `job.py --rounds 20 --hash-n 200000 --matrix-size 120` | `docker run --rm` (native)     | 1 lượt (bỏ lượt `0`) | Theo thời gian job | `5`         |

#### c. Tiêu chí lọc dữ liệu sạch

Trong repository lưu bộ dữ liệu đã chốt cho từng kịch bản; K1 có thêm một đợt retest riêng để kiểm tra độ ổn định, không gộp retest vào bộ K1 ban đầu:

- **K1 ban đầu:** `results/raw/K1-20261224T065301Z/`; **K1 retest:** `results/retest/K1-20261224T180241Z/`; **K2:** `results/raw/K2-20261224T164408Z/`; **K3:** `results/raw/K3-20261224T152404Z/`. Các bộ K1/K2/K3 có 5 lượt mỗi máy và không có lỗi HTTP/socket theo báo cáo tổng hợp.
- **Các đợt thử không đạt:** K1/K2 thử nghiệm có hiện tượng dao động, thiếu lượt hoặc socket timeout đã được loại khỏi bộ số liệu dùng để so sánh chính thức; không trộn các lượt thử này vào bảng kết quả.

---

## 4. KẾT QUẢ KIỂM THỬ VÀ BENCHMARK ĐỊNH LƯỢNG

### 4.1. Tổng hợp trạng thái các hạng mục kiểm thử

| Hạng mục                | Nội dung kiểm thử                      | Kết quả đã ghi nhận                                                      | Trạng thái                        |
| :---------------------- | :------------------------------------- | :----------------------------------------------------------------------- | :-------------------------------- |
| ECR manifest            | Inspect image `v1`                     | Xác nhận `linux/amd64` và `linux/arm64`                                  | Đạt                               |
| Processing Job (K4)     | Chạy `job.py` trên x86 và ARM          | Có dữ liệu 5 lượt/kiến trúc; checksum khớp                               | Đạt                               |
| Script benchmark        | `run.sh`, `report.lua`, `summarize.py` | Tự động hóa đo, lưu log và tổng hợp K1–K3                                | Đạt                               |
| Web API — K1 ban đầu    | `/health`                              | 5 lượt/kiến trúc, 0 lỗi; CV cao                                          | Đã đo; cần diễn giải thận trọng   |
| Web API — K1 retest     | `/health`                              | 5 lượt/kiến trúc, 0 lỗi; CV `6.16%`/`7.49%`                              | Đã retest; chưa đạt ngưỡng CV 5%  |
| Web API — K2            | `/hash?n=200000`                       | ARM `13.261 req/s`, x86 `6.141 req/s`; CV dưới 1%; digest khớp           | Đạt                               |
| Web API — K3            | `/matrix?size=120`                     | ARM `16.102 req/s`, x86 `9.700 req/s`; CV dưới 1%                        | Đạt                               |
| CloudWatch / CPU Credit | H11/H12                                | Có dữ liệu LoadGen; surplus balance/charged bằng 0 trong cửa sổ truy vấn | Đã đối chiếu                      |
| Chi phí                 | Cost per million request/job           | Có bảng tính từ `docs/pricing.md`                                        | Đã tính, là ước tính theo đơn giá |
| S3                      | Đồng bộ tài liệu                       | Đã upload `benchmark-results.md` và `pricing.md` vào `week3/docs/`       | Đạt trong phạm vi hai file        |

### 4.2. Kết quả tổng hợp Web API — K1, K1 retest, K2 và K3

| Kịch bản              | Kiến trúc | `req/s` (mean ± stdev) |       CV | `p50` (ms) | `p95` (ms) | `p99` (ms) | Lỗi | Kết quả ARM so với x86 |
| :-------------------- | :-------- | ---------------------: | -------: | ---------: | ---------: | ---------: | --: | :--------------------- |
| K1 ban đầu `/health`  | x86       |   `1638.816 ± 342.731` | `20.91%` |    `5.444` |   `27.548` |   `36.574` |   0 | —                      |
|                       | ARM       |   `2002.348 ± 199.844` |  `9.98%` |    `4.534` |   `26.068` |   `35.782` |   0 | `+22.18%`              |
| K1 retest `/health`   | x86       |    `1087.182 ± 66.944` |  `6.16%` |    `5.830` |   `27.758` |   `33.912` |   0 | —                      |
|                       | ARM       |    `1159.964 ± 86.933` |  `7.49%` |    `5.074` |   `25.092` |   `32.280` |   0 | `+6.70%`               |
| K2 `/hash?n=200000`   | x86       |        `6.141 ± 0.037` |  `0.60%` | `1296.152` | `1313.904` | `1386.068` |   0 | —                      |
|                       | ARM       |       `13.261 ± 0.058` |  `0.44%` |  `600.138` |  `619.308` |  `642.342` |   0 | `+115.92%`             |
| K3 `/matrix?size=120` | x86       |        `9.700 ± 0.088` |  `0.91%` |  `820.204` |  `826.480` |  `853.744` |   0 | —                      |
|                       | ARM       |       `16.102 ± 0.114` |  `0.71%` |  `491.664` |  `524.396` |  `559.392` |   0 | `+65.99%`              |

K1 ban đầu và K1 retest là hai đợt đo độc lập, không cộng gộp. K1 retest cải thiện CV so với đợt đầu nhưng vẫn cao hơn ngưỡng `5%`; do đó không dùng riêng K1 để khẳng định kiến trúc nào luôn nhanh hơn. K2 và K3 có CV dưới `1%` ở cả hai kiến trúc và phù hợp hơn để so sánh trong điều kiện đo đã thực hiện.

### 4.3. Chi tiết 10 lượt đo K1 và K2

#### a. K1 — `/health` (`results/raw/K1-20261224T065301Z/K1.csv`)

| Lượt | Kiến trúc | Bắt đầu (UTC) | Kết thúc (UTC) |    `req/s` | `mean` (ms) | `p50` (ms) | `p95` (ms) | `p99` (ms) |         Tổng / OK | Lỗi | $L$ (Little) |
| :--: | :-------- | :------------ | :------------- | ---------: | ----------: | ---------: | ---------: | ---------: | ----------------: | :-: | -----------: |
|  1   | `x86`     | `06:54:02Z`   | `06:55:02Z`    | `1048.609` |     `10.66` |     `5.50` |    `32.89` |    `38.17` |   `62954 / 62954` | `0` |      `11.18` |
|  1   | `arm`     | `06:55:02Z`   | `06:56:02Z`    | `1698.713` |      `8.12` |     `4.52` |    `27.54` |    `36.27` | `102078 / 102078` | `0` |      `13.79` |
|  2   | `x86`     | `06:56:02Z`   | `06:57:02Z`    | `1698.208` |      `8.47` |     `5.42` |    `26.45` |    `36.14` | `102059 / 102059` | `0` |      `14.38` |
|  2   | `arm`     | `06:57:02Z`   | `06:58:02Z`    | `1990.721` |      `7.69` |     `4.96` |    `25.38` |    `35.22` | `119555 / 119555` | `0` |      `15.31` |
|  3   | `x86`     | `06:58:02Z`   | `06:59:02Z`    | `1923.975` |      `8.03` |     `5.41` |    `25.42` |    `35.55` | `115506 / 115506` | `0` |      `15.45` |
|  3   | `arm`     | `06:59:02Z`   | `07:00:02Z`    | `2133.915` |      `7.30` |     `4.21` |    `26.14` |    `36.39` | `128118 / 128118` | `0` |      `15.58` |
|  4   | `x86`     | `07:00:02Z`   | `07:01:02Z`    | `1818.646` |      `8.27` |     `5.41` |    `26.08` |    `35.94` | `109267 / 109267` | `0` |      `15.04` |
|  4   | `arm`     | `07:01:02Z`   | `07:02:03Z`    | `1965.281` |      `7.72` |     `4.85` |    `25.83` |    `35.71` | `118164 / 118164` | `0` |      `15.17` |
|  5   | `x86`     | `07:02:03Z`   | `07:03:03Z`    | `1704.644` |      `8.58` |     `5.48` |    `26.90` |    `37.07` | `102411 / 102411` | `0` |      `14.63` |
|  5   | `arm`     | `07:03:03Z`   | `07:04:03Z`    | `2223.112` |      `7.05` |     `4.13` |    `25.45` |    `35.32` | `133584 / 133584` | `0` |      `15.67` |

#### b. K2 — `/hash?n=200000` (`results/raw/K2-20261224T164408Z/K2.csv`)

| Lượt | Kiến trúc | Bắt đầu (UTC) | Kết thúc (UTC) |  `req/s` | `mean` (ms) | `p50` (ms) | `p95` (ms) | `p99` (ms) |   Tổng / OK | Lỗi | $L$ (Little) |
| :--: | :-------- | :------------ | :------------- | -------: | ----------: | ---------: | ---------: | ---------: | ----------: | :-: | -----------: |
|  1   | `x86`     | `16:45:08Z`   | `16:46:09Z`    |  `6.158` |   `1284.82` |  `1293.29` |  `1303.78` |  `1355.61` | `370 / 370` | `0` |       `7.91` |
|  1   | `arm`     | `16:46:09Z`   | `16:47:09Z`    | `13.335` |    `596.62` |   `595.65` |   `612.41` |   `647.50` | `801 / 801` | `0` |       `7.96` |
|  2   | `x86`     | `16:47:09Z`   | `16:48:09Z`    |  `6.075` |   `1300.71` |  `1304.59` |  `1353.71` |  `1508.92` | `365 / 365` | `0` |       `7.90` |
|  2   | `arm`     | `16:48:09Z`   | `16:49:09Z`    | `13.300` |    `598.56` |   `598.11` |   `617.31` |   `630.99` | `799 / 799` | `0` |       `7.96` |
|  3   | `x86`     | `16:49:09Z`   | `16:50:09Z`    |  `6.158` |   `1287.27` |  `1297.28` |  `1302.02` |  `1341.91` | `370 / 370` | `0` |       `7.93` |
|  3   | `arm`     | `16:50:09Z`   | `16:51:09Z`    | `13.234` |    `600.97` |   `601.43` |   `616.69` |   `638.07` | `795 / 795` | `0` |       `7.95` |
|  4   | `x86`     | `16:51:09Z`   | `16:52:09Z`    |  `6.158` |   `1284.45` |  `1292.88` |  `1299.17` |  `1375.40` | `370 / 370` | `0` |       `7.91` |
|  4   | `arm`     | `16:52:09Z`   | `16:53:09Z`    | `13.248` |    `600.63` |   `600.36` |   `621.63` |   `647.42` | `796 / 796` | `0` |       `7.96` |
|  5   | `x86`     | `16:53:09Z`   | `16:54:09Z`    |  `6.158` |   `1285.06` |  `1292.72` |  `1310.84` |  `1348.50` | `370 / 370` | `0` |       `7.91` |
|  5   | `arm`     | `16:54:09Z`   | `16:55:09Z`    | `13.187` |    `603.53` |   `605.14` |   `628.50` |   `647.73` | `792 / 792` | `0` |       `7.96` |

- **Kiểm chứng tính đúng `/hash?n=200000` kèm đợt K2:**
  - `hash-x86.json`: `digest = 9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2`, `elapsed_ms = 157.626`.
  - `hash-arm.json`: `digest = 9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2`, `elapsed_ms = 146.457`.
  - Khớp hoàn toàn với digest đã kiểm thử ở Tuần 2 (và checksum `/matrix?size=120`: `e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549`).

#### c. K1 retest — `/health`

K1 được chạy lại trong thư mục `results/retest/K1-20261224T180241Z/` để kiểm tra độ ổn định. Kết quả trung bình là `1087.182 ± 66.944 req/s` trên x86 và `1159.964 ± 86.933 req/s` trên ARM; CV lần lượt `6.16%` và `7.49%`. Cả hai kiến trúc đều không ghi nhận lỗi. ARM cao hơn khoảng `6.70%`, nhưng vì CV vẫn trên `5%`, kết quả này chỉ cho thấy xu hướng trong đợt retest, chưa đủ để kết luận chênh lệch ổn định.

#### d. K3 — `/matrix?size=120`

| Kiến trúc | `req/s` (mean ± stdev) |      CV | `p50` (ms) | `p95` (ms) | `p99` (ms) | Lỗi |
| :-------- | ---------------------: | ------: | ---------: | ---------: | ---------: | --: |
| x86       |        `9.700 ± 0.088` | `0.91%` |  `820.204` |  `826.480` |  `853.744` |   0 |
| ARM       |       `16.102 ± 0.114` | `0.71%` |  `491.664` |  `524.396` |  `559.392` |   0 |

ARM đạt throughput cao hơn khoảng `65.99%` trong kịch bản ma trận này. Các số liệu có CV dưới `1%`, cho thấy độ dao động giữa các lượt thấp trong phạm vi phép đo.

### 4.4. Phân tích hiệu năng, độ ổn định và giới hạn đo

- **K1 (`/health`):** Đợt đo ban đầu cho ARM `2002.348 req/s` và x86 `1638.816 req/s`, chênh lệch `+22.18%`. Tuy nhiên CV tương ứng `9.98%` và `20.91%` khá cao. K1 retest cho ARM `1159.964 req/s`, x86 `1087.182 req/s`, chênh lệch giảm còn `+6.70%`; CV vẫn là `7.49%` và `6.16%`. Cả hai đợt đều không có lỗi request. Vì CV của retest vẫn vượt `5%`, K1 nên được xem là workload nhẹ có độ biến động đáng kể, không phải căn cứ chính để kết luận hiệu năng.
- **K2 (`/hash?n=200000`):** ARM đạt `13.261 req/s`, x86 đạt `6.141 req/s`, tương đương ARM cao hơn `115.92%`. CV lần lượt `0.44%` và `0.60%`; p50 giảm từ `1296.152 ms` xuống `600.138 ms`. Digest của hai kiến trúc khớp hoàn toàn. Đây là kết quả có độ ổn định cao trong các phép đo đã thực hiện.
- **K3 (`/matrix?size=120`):** ARM đạt `16.102 req/s`, x86 đạt `9.700 req/s`, cao hơn `65.99%`. CV lần lượt `0.71%` và `0.91%`; p50 của ARM thấp hơn (`491.664 ms` so với `820.204 ms`). Kết quả cho thấy lợi thế ARM trong workload ma trận cụ thể này.
- **K4 (Processing Job):** x86 có thời gian job trung bình `5.055 s`, ARM `5.197 s`; x86 nhanh hơn khoảng `2.73%`. Kết quả checksum khớp. Đây là workload batch đơn luồng nên kết quả không đồng nghĩa kiến trúc x86 luôn mạnh hơn; nó phản ánh hành vi của đúng chương trình và cấu hình job được thử nghiệm.
- **So sánh với Tuần 2:** phép gọi đơn `/hash` ở Tuần 2 không đại diện cho hiệu năng dưới tải đồng thời. K2 Tuần 3 dùng tải lặp nhiều kết nối và 5 lượt đo, vì vậy không nên so trực tiếp latency đơn lẻ Tuần 2 với latency dưới tải Tuần 3.
- **Giới hạn:** kết quả chỉ áp dụng cho hai loại instance, image, phiên bản phần mềm, tham số tải và thời gian thử nghiệm đã nêu. CloudWatch dùng chu kỳ 5 phút nên không phản ánh spike ngắn; H12 chỉ xác nhận các datapoint trong cửa sổ truy vấn. Chi phí là ước tính theo đơn giá, không phải hóa đơn thực tế.

### 4.5. Kết quả K3 & K4 — Processing Job

**K3 (`/matrix?size=120`):** kết quả được trình bày tại Mục 4.2 và 4.3. ARM đạt `16.102 req/s`, x86 đạt `9.700 req/s`; CV lần lượt `0.71%` và `0.91%`; không ghi nhận lỗi.

**K4 (`job.py --rounds 20 --hash-n 200000 --matrix-size 120`):** tổng hợp 5 lượt chính thức mỗi kiến trúc, không tính lượt `0` dùng làm warm-up.

| Kiến trúc               | `total_s` (mean ± stdev) |      CV | `rounds_per_s` (mean) | Kết quả checksum |
| :---------------------- | :----------------------: | ------: | --------------------: | :--------------- |
| `x86_64` (`t3.small`)   |     `5.055 ± 0.025`      | `0.50%` |               `3.956` | Khớp             |
| `aarch64` (`t4g.small`) |     `5.197 ± 0.072`      | `1.39%` |               `3.849` | Khớp             |

X86 hoàn thành job nhanh hơn khoảng `2.73%`. Tuy nhiên, chi phí ước tính mỗi job của ARM thấp hơn khoảng `15.08%` theo mô hình giá được trình bày ở Mục 5. `job.py` chạy đơn luồng nên chỉ tận dụng một trong hai vCPU của mỗi instance; cần giữ giới hạn này khi diễn giải kết quả.

### 4.6. Vấn đề gặp phải và hướng xử lý

| Vấn đề / hạng mục                                                 | Ảnh hưởng                                                 | Hướng xử lý                                                                                       |
| :---------------------------------------------------------------- | :-------------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| CV K1 ban đầu cao và K1 retest vẫn trên `5%`                      | Chênh lệch K1 chưa đủ ổn định để kết luận mạnh            | Giữ tách biệt hai đợt đo; công bố CV và xem K1 là workload tham khảo                              |
| Timeout SSH cổng `22` khi kéo kết quả bằng `scp`                  | Không truyền được file khi IP quản trị chưa được cho phép | Mở rule tạm theo IP quản trị, truyền file xong thì gỡ rule                                        |
| Các đợt đo thử K1/K2 có dao động, thiếu lượt hoặc socket timeout  | Không đạt tiêu chí dữ liệu sạch                           | Loại các đợt thử không đạt; dùng bộ dữ liệu đã chốt và lưu log                                    |
| Quyền `cloudwatch:ListMetrics` bị explicit deny trong Learner Lab | Không thể thực hiện một số thao tác liệt kê metric        | Không tìm cách vượt quyền; sử dụng các metric/query có quyền truy cập được và lưu JSON minh chứng |
| CloudWatch tổng hợp theo chu kỳ 5 phút                            | Có thể bỏ qua spike ngắn                                  | Nêu rõ giới hạn khi phân tích CPU/network                                                         |
| S3 mới xác nhận upload hai tài liệu                               | Không thể khẳng định toàn bộ evidence đã được backup      | Ghi rõ phạm vi hai file đã upload; chỉ mở rộng tuyên bố khi có output `aws s3 ls` xác nhận        |

## 5. QUẢN LÝ TÀI NGUYÊN, TAG VÀ CHI PHÍ

- **Region/AZ:** `us-east-1` / `us-east-1a`.
- **Instances:** `bench-x86` (`t3.small`), `bench-arm` (`t4g.small`), `bench-loadgen` (`t3.medium`).
- **Storage:** hai máy benchmark sử dụng EBS `20 GiB gp3`.
- **CPU Credit:** hai máy benchmark được cấu hình `Unlimited`. H12 không ghi nhận `CPUSurplusCreditBalance` hoặc `CPUSurplusCreditsCharged` khác 0 trong cửa sổ truy vấn 24 giờ đã nêu.
- **ECR/S3:** image `arm-vs-x86-app:v1`; bucket `arm-vs-x86-hoang-189674884472`. Đã upload `docs/benchmark-results.md` và `docs/pricing.md` vào `week3/docs/`.

### 5.1. Chi phí ước tính theo một triệu request

Công thức quy đổi chi phí compute:

`cost_per_1M = hourly_instance_price / (req_per_second × 3600) × 1,000,000`

Các kết quả dưới đây sử dụng đơn giá và phương pháp tính được ghi trong `docs/pricing.md`; đây là ước tính theo thời gian xử lý, không phải số tiền trên hóa đơn AWS.

| Kịch bản  | x86 (`t3.small`) | ARM (`t4g.small`) |
| :-------- | ---------------: | ----------------: |
| K1 retest |      `$0.005874` |       `$0.004548` |
| K2        |      `$1.039994` |       `$0.397820` |
| K3        |      `$0.658413` |       `$0.327630` |

Trong các kịch bản K1 retest, K2 và K3, chi phí ước tính trên một triệu request của ARM thấp hơn x86. K1 có độ biến động cao nên cần thận trọng khi dùng con số này để đưa ra quyết định.

### 5.2. Chi phí ước tính mỗi Processing Job

Theo mô hình tính chi phí EC2 và EBS được ghi trong `docs/pricing.md`:

| Kiến trúc         | Thời gian trung bình | Chi phí ước tính/job |
| :---------------- | -------------------: | -------------------: |
| x86 (`t3.small`)  |            `5.055 s` | khoảng `$0.00003227` |
| ARM (`t4g.small`) |            `5.197 s` | khoảng `$0.00002741` |

X86 hoàn thành job nhanh hơn khoảng `2.73%`, nhưng chi phí ước tính mỗi job của ARM thấp hơn khoảng `15.08%`. `job.py` chạy đơn luồng; so sánh này không đại diện cho workload đa luồng hoặc mọi ứng dụng thực tế.

### 5.3. Lưu ý về CPU Credit và phạm vi chi phí

Giá CPU surplus được ghi trong `docs/pricing.md`: T3 là `$0.05/vCPU-hour`, T4g là `$0.04/vCPU-hour`. Dữ liệu H12 không ghi nhận surplus credit bị tính phí trong khoảng truy vấn, nhưng không thể suy ra tổng chi phí AWS bằng 0. Chi phí thực tế còn phụ thuộc thời gian instance chạy, EBS, lưu trữ/truyền dữ liệu và các tài nguyên khác.

- **Dọn dẹp:** gỡ rule SSH tạm sau khi truyền file; kết thúc phiên bằng `End Lab` theo quy trình Learner Lab.
- **Kiểm soát repository:** không commit `.history/`, private key `labsuser.pem` hoặc thông tin truy cập nhạy cảm.

## 6. KHAI BÁO SỬ DỤNG AI

### 6.1. Công cụ AI đã sử dụng

- **Công cụ:** ChatGPT
- **Mục đích:** Hỗ trợ kiểm tra số liệu CSV, tính toán trung bình/độ lệch chuẩn/định luật Little, hướng dẫn xử lý lỗi `scp`/Git và sắp xếp cấu trúc báo cáo theo mẫu Tuần 2.
- **Nguyên tắc sử dụng:** Mọi số liệu benchmark K1, K2, mã digest/checksum, Instance ID, Private IP và đường dẫn file đều lấy trực tiếp từ log và ảnh thực nghiệm; AI không tự sinh số liệu cho các mục chưa có dữ liệu (`K3`, `K4`, `pricing.md`, CloudWatch, giờ làm thực tế).

### 6.2. Phạm vi nội dung cần sinh viên kiểm tra trước khi nộp

1. Đối chiếu lại toàn bộ số liệu trong Mục 4.2–4.3 với `K1.csv` và `K2.csv` trong repository.
2. Đối chiếu K1 retest, K2, K3, K4, đơn giá `docs/pricing.md`, CPU Credit, CloudWatch và Worklog (`docs/Worklog.md`).
3. Kiểm tra ảnh trong `evidence/week3/benchmark/` đã cắt hết thông tin nhạy cảm (`Account ID`, email `voclabs`, IP `Hoang-Window`) trước khi push.
4. Xác nhận trạng thái các link ảnh bằng `check_image_links.sh`.

---

## 7. KẾT LUẬN VÀ KẾ HOẠCH TIẾP THEO

### 7.1. Kết luận Tuần 3

Trong Tuần 3, nhóm đã hoàn thiện môi trường benchmark gồm ba EC2 cùng AZ `us-east-1a`, xác nhận image multi-architecture, chạy Processing Job và thực hiện các phép đo K1–K4 trên hai kiến trúc. Hoàng phụ trách xác nhận cấu hình hạ tầng, EBS, CPU Credit, giám sát CloudWatch, cập nhật phân tích chi phí và đồng bộ hai tài liệu kỹ thuật lên S3. Việt phụ trách image manifest, Processing Job, script và phần lớn quy trình benchmark Web API.

Kết quả không cho thấy một kiến trúc luôn nhanh hơn trong mọi workload. Với K2 (`/hash`) và K3 (`/matrix`), ARM có throughput cao hơn lần lượt khoảng `115.92%` và `65.99%`, đồng thời độ dao động thấp (CV dưới `1%`). Với K4, x86 hoàn thành job nhanh hơn khoảng `2.73%`, nhưng chi phí ước tính mỗi job của ARM thấp hơn khoảng `15.08%`. K1 là workload nhẹ có CV cao; kể cả sau retest, CV vẫn trên `5%`, nên kết quả K1 cần được diễn giải thận trọng.

Về hạ tầng, hai máy benchmark dùng EBS `20 GiB gp3` và CPU Credit `Unlimited`. Trong cửa sổ H12 được truy vấn, không ghi nhận CPU surplus credit bị tính phí. CloudWatch H11 không cho thấy CPU load generator bị bão hòa kéo dài, nhưng độ phân giải 5 phút không loại trừ spike ngắn. Các con số chi phí là ước tính theo đơn giá và thời gian xử lý, không phải hóa đơn thực tế.

Nhìn chung, kết quả tuần này cho thấy lựa chọn x86 hay ARM nên dựa trên đặc điểm workload, độ ổn định, thời gian xử lý và chi phí tổng thể; không nên kết luận ARM luôn vượt trội chỉ từ một kịch bản benchmark.

### 7.2. Kế hoạch tiếp theo

Trong Tuần 4, nhóm tập trung hoàn thiện, kiểm thử tổng thể và nghiệm thu dự án so sánh hiệu năng ARM và x86 trên AWS EC2. Các công việc cụ thể như sau:

1. **Hoàn thiện và kiểm chứng kết quả benchmark**
   - Đối chiếu toàn bộ số liệu K1–K4 với các file CSV/JSON gốc, kết quả tổng hợp và `docs/benchmark-results.md`.
   - Kiểm tra tính nhất quán của các chỉ số throughput (req/s), latency (p50, p95, p99), độ ổn định (CV) và chi phí trên 1 triệu request.
   - Rà soát các giới hạn của phép đo, ảnh hưởng của CPU Credit, thời gian warm-up và sự khác biệt giữa các workload.
   - Không loại bỏ các kết quả chưa ổn định; cần ghi rõ nguyên nhân và giới hạn khi diễn giải.

2. **Tổng hợp các vấn đề tương thích khi chuyển ứng dụng sang ARM**
   - Lập danh sách các vấn đề tương thích đã gặp trong quá trình xây dựng và chạy ứng dụng trên kiến trúc `arm64`, so sánh với `x86_64`.
   - Ghi rõ biểu hiện, nguyên nhân, cách khắc phục và trạng thái xử lý của từng vấn đề.
   - Rà soát các thành phần như Docker base image, thư viện/phụ thuộc, kiến trúc binary, Docker multi-platform manifest và quá trình chạy Processing Job.
   - Bổ sung nội dung vào `docs/compatibility-issues.md`, chỉ ghi nhận các vấn đề nhóm thực sự gặp và kiểm chứng được.

3. **Hoàn thiện Worklog và lịch sử phát triển**
   - Đối chiếu `docs/Worklog.md` với file phân công và lịch sử Git để xác nhận công việc của từng thành viên.
   - Ghi nhận vai trò, nhiệm vụ và số giờ làm việc thực tế của từng thành viên; không sử dụng số giờ ước lượng.
   - Kiểm tra các commit trong tuần, trạng thái push và việc đồng bộ nhánh theo thống nhất của nhóm.
   - Đảm bảo Worklog được lưu trong repository và có thể đối chiếu với các thay đổi thực tế.

4. **Đồng bộ và hoàn thiện minh chứng**
   - Kiểm tra các file source code, cấu hình, kết quả benchmark, ảnh chụp màn hình và log đã được commit, push lên Git.
   - Kiểm tra các file đã upload lên S3 và xác nhận bằng kết quả `aws s3 ls`; chỉ báo cáo những file có minh chứng kiểm chứng được.
   - Rà soát cấu trúc thư mục `evidence/`, quy tắc đặt tên ảnh và khả năng truy xuất từng minh chứng.
   - Đảm bảo ảnh chụp AWS Console/CLI thể hiện được thông tin Account ID, Region và thời gian khi phù hợp.

5. **Kiểm thử tổng thể và tối ưu chi phí**
   - Kiểm tra lại ứng dụng trên cả hai kiến trúc EC2 `t3` (x86) và `t4g` (ARM), xác nhận dịch vụ hoạt động đúng và kết quả xử lý nhất quán.
   - Kiểm tra ECR, CloudWatch, cấu hình EC2, EBS và các tài nguyên liên quan.
   - Tổng hợp chi phí vận hành, đánh giá lựa chọn kiến trúc theo từng workload và nêu rõ trade-off giữa hiệu năng, độ ổn định và chi phí.
   - Dừng hoặc xóa các tài nguyên AWS không còn sử dụng sau khi hoàn tất kiểm thử, tuân thủ giới hạn và ngân sách AWS Learner Lab.

6. **Hoàn thiện báo cáo và chuẩn bị nghiệm thu**
   - Rà soát nội dung báo cáo, số liệu, bảng biểu, link minh chứng, chính tả và định dạng Markdown.
   - Hoàn thiện sơ đồ kiến trúc, mô tả quy trình triển khai và kết quả thực nghiệm.
   - Chuẩn bị kịch bản demo và video minh họa không quá 10 phút.

---

## 8. DANH MỤC TÀI LIỆU VÀ MINH CHỨNG TRONG REPOSITORY

- Repository chính: [levhoang84/arm-vs-x86](https://github.com/levhoang84/arm-vs-x86)
- Báo cáo Tuần 2: `report/bao-cao-tuan-2.md`
- Báo cáo Tuần 3: `report/bao-cao-tuan-3.md`
- Báo cáo kỹ thuật benchmark: `docs/benchmark-results.md`
- Tài liệu chi phí: `docs/pricing.md`
- Worklog: `docs/Worklog.md`
- Script benchmark: `benchmark/run.sh`, `benchmark/report.lua`, `benchmark/summarize.py`
- Dữ liệu K1 ban đầu: `results/raw/K1-20261224T065301Z/`
- Dữ liệu K1 retest: `results/retest/K1-20261224T180241Z/`
- Dữ liệu K2: `results/raw/K2-20261224T164408Z/`
- Dữ liệu K3: `results/raw/K3-20261224T152404Z/`
- Dữ liệu Processing Job K4: `results/raw/job-x86_64-0..5.json`, `results/raw/job-aarch64-0..5.json`
- Minh chứng ECR manifest: `evidence/week3/manifest/`
- Minh chứng Processing Job: `evidence/week3/processing-job/`
- Minh chứng Web API và hạ tầng: `evidence/week3/benchmark/`
- Minh chứng cấu hình hạ tầng/CPU Credit/CloudWatch: `evidence/week3/infrastructure/`
- Các file H12 CPU surplus: `2026-12-25_H12-x86-CPUSurplusCreditBalance.json`, `2026-12-25_H12-x86-CPUSurplusCreditsCharged.json`, `2026-12-25_H12-arm-CPUSurplusCreditBalance.json`, `2026-12-25_H12-arm-CPUSurplusCreditsCharged.json`, `2026-12-25_H12-cpu-surplus-summary.md`
- S3 đã xác nhận có: `week3/docs/benchmark-results.md`, `week3/docs/pricing.md`
