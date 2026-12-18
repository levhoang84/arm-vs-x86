# BÁO CÁO CÔNG VIỆC TUẦN 1

## ĐỀ TÀI: COMPARING x86 AND ARM (GRAVITON t4g) FOR WEB APPLICATIONS AND DATA PROCESSING

- **Môn học:** Cloud Computing – Đợt 2 – HK1 2026–2027
- **Nhóm:** Networking & Compute
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Thời gian thực hiện:** Tuần 1
- **Số lượng thành viên:** 2 sinh viên

---

## 1. Mục tiêu tuần 1

Trong tuần đầu tiên, nhóm tập trung nghiên cứu sự khác biệt giữa hai kiến trúc CPU x86 và ARM (AWS Graviton), tìm hiểu các dịch vụ AWS cần thiết và xây dựng thiết kế kiến trúc tổng thể cho hệ thống thử nghiệm.

Đề tài hướng đến việc đánh giá hiệu năng, chi phí và khả năng tương thích khi triển khai cùng một ứng dụng Web API kết hợp tác vụ xử lý dữ liệu trên hai loại máy chủ EC2: `t3.small` sử dụng kiến trúc x86_64 và `t4g.small` sử dụng kiến trúc ARM64.

Các mục tiêu chính trong tuần gồm:

- Tìm hiểu sự khác biệt giữa kiến trúc x86_64 và ARM64, đặc biệt là dòng AWS Graviton2.
- Nghiên cứu đặc điểm của EC2 t3.small và t4g.small, bao gồm CPU, bộ nhớ và cơ chế CPU Credit.
- Tìm hiểu Docker multi-architecture và cách sử dụng Docker Buildx để tạo image hỗ trợ nhiều kiến trúc CPU.
- Tìm hiểu vai trò của Amazon ECR, Amazon S3 và Amazon CloudWatch trong hệ thống.
- Xác định chức năng ứng dụng, tiêu chí so sánh và phương pháp benchmark.
- Thiết kế sơ đồ kiến trúc tổng thể cho hệ thống.
- Chuẩn bị môi trường AWS Learner Lab, kiểm tra VPC, Subnet và quyền LabRole.
- Tạo Security Group, S3 bucket, ECR repository và gắn tag cho các tài nguyên.
- Chuẩn bị cấu trúc Git repository, tài liệu và bằng chứng triển khai cho các tuần tiếp theo.

---

## 2. Nội dung công việc

### 2.1. Tìm hiểu kiến trúc x86 và ARM (Graviton)

Nhóm tiến hành nghiên cứu hai kiến trúc CPU được sử dụng trong đề tài.

**Kiến trúc x86_64:**

x86_64 là kiến trúc bộ xử lý 64-bit phổ biến trên các hệ thống máy tính và máy chủ, được sử dụng bởi nhiều dòng CPU của Intel và AMD.

Trong đề tài, nhóm lựa chọn EC2 `t3.small` làm môi trường đại diện cho kiến trúc x86_64.

**Kiến trúc ARM64 – AWS Graviton:**

ARM64 là kiến trúc bộ xử lý 64-bit dựa trên tập lệnh ARM. AWS phát triển dòng CPU Graviton nhằm cung cấp hiệu năng và hiệu quả chi phí cho các ứng dụng chạy trên nền tảng AWS.

Trong đề tài, nhóm lựa chọn EC2 `t4g.small`, sử dụng CPU AWS Graviton2, làm môi trường đại diện cho kiến trúc ARM64.

Hai môi trường sẽ được sử dụng để chạy cùng một ứng dụng và cùng kịch bản kiểm thử, từ đó đánh giá sự khác biệt về hiệu năng và chi phí.

### 2.2. Tìm hiểu EC2 t3.small và t4g.small

Nhóm tìm hiểu đặc điểm của hai loại EC2 dự kiến sử dụng trong thực nghiệm.

| Tiêu chí             | EC2 t3.small             | EC2 t4g.small           |
| -------------------- | ------------------------ | ----------------------- |
| Kiến trúc CPU        | x86_64                   | ARM64                   |
| Bộ xử lý             | Intel/AMD compatible     | AWS Graviton2           |
| vCPU                 | 2                        | 2                       |
| RAM                  | 2 GiB                    | 2 GiB                   |
| Loại instance        | Burstable                | Burstable               |
| Hệ điều hành dự kiến | Amazon Linux 2023 x86_64 | Amazon Linux 2023 ARM64 |

Cả hai instance đều thuộc nhóm máy chủ có khả năng sử dụng CPU vượt mức cơ bản trong một khoảng thời gian nhờ cơ chế CPU Credit.

Nhóm cũng tìm hiểu về CPUCreditBalance và cách theo dõi CPU Credit để tránh ảnh hưởng đến kết quả benchmark.

Bên cạnh đó, nhóm tra cứu giá On-Demand của hai loại máy chủ trong Region `us-east-1`. Theo thông tin giá ghi nhận trong quá trình tra cứu:

| Instance  | Giá tham khảo theo giờ |
| --------- | ---------------------: |
| t3.small  |         0,0208 USD/giờ |
| t4g.small |         0,0168 USD/giờ |

Các mức giá trên được ghi nhận tại thời điểm tra cứu và cần được đối chiếu lại khi triển khai thực tế. Chi phí cuối cùng còn phụ thuộc vào thời gian sử dụng, EBS, lưu trữ và các dịch vụ liên quan.

_Hình 1. Thông tin giá tham khảo của EC2 t3.small và t4g.small._
![Hình 1. Thông tin giá tham khảo của EC2 t3.small và t4g.small](../evidence/week1/2026-12-11_pricing-t3-t4g.png)

### 2.3. Tìm hiểu Docker Multi-Architecture và Amazon ECR

Nhóm nghiên cứu cách xây dựng Docker image có khả năng chạy trên nhiều kiến trúc CPU khác nhau.

Thông thường, Docker image được xây dựng cho một nền tảng cụ thể. Vì vậy, image dành cho x86_64 không thể mặc định chạy trực tiếp trên ARM64.

Để giải quyết vấn đề này, nhóm tìm hiểu Docker Buildx và multi-platform build.

Hai nền tảng cần hỗ trợ gồm:

- `linux/amd64`: dành cho EC2 t3.small.
- `linux/arm64`: dành cho EC2 t4g.small.

Sau khi xây dựng, các image sẽ được đẩy lên Amazon Elastic Container Registry (ECR).

Amazon ECR là dịch vụ lưu trữ và quản lý container image trên AWS. Trong đề tài, nhóm sử dụng ECR để lưu trữ image đa kiến trúc và phục vụ quá trình triển khai lên hai môi trường EC2.

Repository dự kiến sử dụng:

`arm-vs-x86-app`

Trong tuần đầu, nhóm đã tạo repository ECR và kiểm tra khả năng truy cập bằng lệnh đăng nhập AWS CLI. Việc build và push image đa kiến trúc sẽ được thực hiện trong tuần tiếp theo.

### 2.4. Thiết kế kiến trúc hệ thống

Sau khi nghiên cứu các dịch vụ AWS và xác định phương pháp so sánh, nhóm tiến hành thiết kế kiến trúc tổng thể cho đề tài.

Hệ thống dự kiến gồm hai môi trường triển khai độc lập:

- **Environment A:** EC2 t3.small chạy ứng dụng trên kiến trúc x86_64.
- **Environment B:** EC2 t4g.small chạy cùng ứng dụng trên kiến trúc ARM64.

Ứng dụng bao gồm hai thành phần chính:

- Web API: tiếp nhận yêu cầu HTTP từ người dùng và xử lý các chức năng của ứng dụng.
- Data Processing Job: thực hiện các tác vụ xử lý dữ liệu nhằm đánh giá khả năng tính toán của hai kiến trúc CPU.

Quy trình hoạt động dự kiến:

1. Developer quản lý mã nguồn ứng dụng bằng Git.
2. Docker Buildx tạo image hỗ trợ cả amd64 và arm64.
3. Image được đẩy lên Amazon ECR.
4. EC2 t3.small tải image dành cho x86_64.
5. EC2 t4g.small tải image dành cho ARM64.
6. Hai máy chạy cùng phiên bản ứng dụng và cùng chức năng.
7. Công cụ benchmark gửi các yêu cầu kiểm thử đến từng máy riêng biệt.
8. CloudWatch theo dõi các chỉ số hoạt động của EC2.
9. Kết quả benchmark và log được lưu trữ trên Amazon S3 để phục vụ phân tích.

Để đảm bảo tính công bằng, nhóm định hướng sử dụng cùng dữ liệu đầu vào, cùng kịch bản tải và cùng điều kiện thử nghiệm cho cả hai môi trường.

_Hình 2. Sơ đồ kiến trúc tổng thể hệ thống so sánh x86 và ARM Graviton._
![Hình 2. Sơ đồ kiến trúc tổng thể hệ thống so sánh x86 và ARM](../docs/image/architecture.png)

### 2.5. Tìm hiểu và chuẩn bị môi trường AWS Learner Lab

Nhóm sử dụng AWS Academy Learner Lab làm môi trường thực hành và triển khai đề tài.

Các công việc đã thực hiện:

- Khởi động AWS Learner Lab và truy cập AWS Management Console.
- Lựa chọn Region `us-east-1` (US East – N. Virginia).
- Cấu hình và kiểm tra AWS CLI.
- Sử dụng lệnh `aws sts get-caller-identity` để xác nhận tài khoản và danh tính phiên làm việc.
- Kiểm tra các giới hạn tài nguyên của Learner Lab.
- Theo dõi ngân sách còn lại trong môi trường học tập.

Tài khoản AWS được nhóm sử dụng để tạo các tài nguyên nền tảng có Account ID kết thúc bằng `884472`.

Nhóm thống nhất sử dụng chung một môi trường AWS Learner Lab để quản lý các tài nguyên của dự án. Thành viên cần kiểm tra đúng tài khoản và Region trước khi thực hiện các thao tác trên AWS.

### 2.6. Tìm hiểu và kiểm tra Amazon VPC

Nhóm tìm hiểu cách AWS tổ chức mạng riêng ảo thông qua Amazon VPC.

VPC giúp xác định phạm vi mạng, dải địa chỉ IP và các thiết lập kết nối giữa các tài nguyên AWS.

Trong quá trình kiểm tra, nhóm sử dụng Default VPC có sẵn trong Region `us-east-1`.

Thông tin VPC đã ghi nhận:

| Thành phần       | Giá trị                 |
| ---------------- | ----------------------- |
| VPC ID           | `vpc-05775a3e7f2a22950` |
| CIDR             | `172.31.0.0/16`         |
| Internet Gateway | `igw-01f72b3382c87230b` |
| Region           | `us-east-1`             |

Nhóm kiểm tra các Subnet, Availability Zone, Route Table và Internet Gateway để xác định khả năng kết nối mạng của môi trường.

Các Subnet hiện có hỗ trợ cấp Public IPv4 tự động. Route Table có tuyến nội bộ `172.31.0.0/16` và tuyến Internet `0.0.0.0/0` thông qua Internet Gateway.

Nhóm dự kiến sử dụng cùng một Availability Zone cho hai EC2 để hạn chế khác biệt về điều kiện mạng khi so sánh.

Qua kiểm tra, Default VPC đáp ứng nhu cầu mạng cơ bản của đề tài nên nhóm không tạo thêm VPC mới.

_Hình 3. Thông tin VPC, Subnet và Internet Gateway trong AWS Console._
![Hình 3. Thông tin VPC, Subnet và Internet Gateway trong AWS Console.](../evidence/week1/2026-12-10_network-check.png)

### 2.7. Tạo và cấu hình Security Group

Nhóm tạo Security Group để kiểm soát lưu lượng mạng truy cập vào các máy EC2 của dự án.

Thông tin Security Group:

| Thuộc tính        | Giá trị                 |
| ----------------- | ----------------------- |
| Name              | `arm-vs-x86-sg`         |
| Security Group ID | `sg-05d322b8d986b1a78`  |
| VPC               | `vpc-05775a3e7f2a22950` |

Nhóm cấu hình các quy tắc inbound:

| Cổng | Giao thức | Mục đích                    |
| ---- | --------- | --------------------------- |
| 22   | TCP       | Kết nối SSH để quản trị EC2 |
| 8080 | TCP       | Truy cập Web API            |

Các quy tắc được giới hạn theo địa chỉ IP của thành viên nhóm dưới dạng `/32`, không sử dụng `0.0.0.0/0`.

Việc giới hạn nguồn truy cập giúp tăng cường bảo mật và tránh mở các cổng dịch vụ không cần thiết ra Internet.

_Hình 4. Security Group arm-vs-x86-sg và các quy tắc inbound._
![Hình 4. Security Group arm-vs-x86-sg và các quy tắc inbound.](../evidence/week1/2026-12-11_sg-console_inbound-rules.png)

### 2.8. Kiểm tra quyền IAM LabRole và LabInstanceProfile

Nhóm tìm hiểu cách sử dụng quyền IAM được cung cấp trong môi trường AWS Learner Lab.

Theo yêu cầu của môn học, nhóm sử dụng các quyền có sẵn như `LabRole` và `LabInstanceProfile`, không tự tạo IAM User hoặc IAM Role mới.

LabInstanceProfile có chứa LabRole và được dự kiến gắn vào các EC2 khi triển khai ở tuần tiếp theo.

Vai trò này giúp EC2 sử dụng quyền AWS được cấp để truy cập những dịch vụ cần thiết mà không phải lưu Access Key và Secret Key trực tiếp trong mã nguồn.

Nhóm đã kiểm tra thông tin LabRole, Instance Profile và ghi nhận các thông tin cần thiết vào tài liệu cấu hình IAM.

Quyền truy cập thực tế còn phụ thuộc vào policy do Learner Lab cung cấp. Khi gặp lỗi AccessDenied, nhóm sẽ ghi nhận lỗi và xử lý theo quyền được cấp, không tự ý tạo hoặc sửa IAM Role.

_Hình 5. Thông tin LabRole và LabInstanceProfile._
![Hình 5.  Thông tin LabRole và LabInstanceProfile.](../evidence/week1/2026-12-10_iam-check.png)

### 2.9. Tạo và kiểm tra Amazon S3

Nhóm sử dụng Amazon Simple Storage Service (S3) làm dịch vụ lưu trữ dữ liệu cho dự án.

S3 dự kiến được sử dụng để lưu:

- Kết quả benchmark của EC2 t3.small và t4g.small.
- Log phục vụ phân tích.
- Các tệp dữ liệu đầu vào và kết quả xử lý khi cần thiết.

Nhóm đã tạo bucket:

`arm-vs-x86-hoang-189674884472`

Các cấu hình và thao tác đã thực hiện:

- Tạo S3 bucket trong môi trường AWS của nhóm.
- Bật Block Public Access để ngăn truy cập công khai.
- Gắn tag nhận diện dự án và người phụ trách.
- Thử nghiệm upload, liệt kê và đọc tệp mẫu.
- Xóa tệp kiểm tra sau khi hoàn thành.

Sau khi kiểm tra, tệp thử nghiệm đã được xóa và bucket không còn tệp kiểm tra.

Việc sử dụng S3 giúp nhóm có thể lưu trữ và quản lý kết quả thực nghiệm tập trung trong các tuần tiếp theo.

_Hình 6. S3 bucket của dự án và cấu hình Block Public Access._
![Hình 6.  S3 bucket của dự án và cấu hình Block Public Access.](../evidence/week1/2026-12-11_s3-create.png)

### 2.10. Tạo và kiểm tra Amazon ECR Repository

Nhóm tạo Amazon ECR Repository để chuẩn bị lưu trữ Docker image của ứng dụng.

Thông tin repository:

| Thuộc tính         | Giá trị                                                       |
| ------------------ | ------------------------------------------------------------- |
| Repository name    | `arm-vs-x86-app`                                              |
| Region             | `us-east-1`                                                   |
| Repository URI     | `189674884472.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app` |
| Image scan on push | Enabled                                                       |

Sau khi tạo repository, nhóm kiểm tra bằng AWS CLI và thực hiện lệnh lấy thông tin đăng nhập ECR.

Lệnh kiểm tra:

```bash
aws ecr describe-repositories \
  --repository-names arm-vs-x86-app \
  --region us-east-1 \
  --no-cli-pager
```

Lệnh kiểm tra đăng nhập:

```bash
aws ecr get-login-password \
  --region us-east-1
```

Nhóm xác nhận lệnh lấy ECR authentication token hoạt động. Token không được in hoặc lưu trực tiếp vào tài liệu dự án.

Việc build và push Docker image sẽ được thực hiện trong tuần 2.

_Hình 7. ECR Repository arm-vs-x86-app trong AWS Console._
![Hình 7.  ECR Repository arm-vs-x86-app trong AWS Console.](../evidence/week1/2026-12-11_ecr-repo.png)

### 2.11. Gắn tag và quản lý tài nguyên

Để thuận tiện cho việc quản lý và nhận diện tài nguyên AWS, nhóm thống nhất sử dụng các tag chính:

| Tag Key | Giá trị             | Mục đích                         |
| ------- | ------------------- | -------------------------------- |
| Project | `arm-vs-x86`        | Xác định tài nguyên thuộc đề tài |
| Owner   | `Hoang` hoặc `Viet` | Xác định người phụ trách         |
| Name    | Tên tài nguyên      | Nhận diện tài nguyên cụ thể      |

Nhóm đã gắn tag cho các tài nguyên nền tảng có hỗ trợ, bao gồm:

- Security Group `arm-vs-x86-sg`.
- S3 bucket `arm-vs-x86-hoang-189674884472`.
- ECR repository `arm-vs-x86-app`.

Nhóm sử dụng AWS Resource Groups Tagging API để kiểm tra các tài nguyên có tag `Project=arm-vs-x86`.

Việc gắn tag giúp nhóm dễ dàng tìm kiếm, kiểm tra và quản lý tài nguyên, đồng thời hỗ trợ quá trình dọn dẹp sau mỗi buổi thực hành.

_Hình 8. Kết quả kiểm tra tag Project=arm-vs-x86 trên AWS._
![Hình 8. Kết quả kiểm tra tag Project=arm-vs-x86 trên AWS.](../evidence/week1/2026-12-11_tags-check.png)

### 2.12. Chuẩn bị tài liệu và cấu trúc dự án

Nhóm chuẩn bị cấu trúc Git repository nhằm quản lý mã nguồn, tài liệu và bằng chứng triển khai.

Cấu trúc dự án được tổ chức như sau:

```text
arm-vs-x86/
├── app/
│   ├── app.py
│   ├── compute.py
│   ├── Dockerfile
│   ├── job.py
│   └── requirements.txt
├── docs/
│   ├── image/
│   │   └── architecture.png
│   ├── app-design.md
│   ├── benchmark-plan.md
│   ├── compatibility-issues.md
│   ├── compatibility-plan.md
│   ├── iam-config.md
│   ├── network-config.md
│   ├── notes-container.md
│   ├── notes-infrastructure.md
│   └── pricing.md
├── evidence/
├── infra/
│   └── setup.sh
├── report/
│   └── bao-cao-tuan-1.md
├── .gitignore
└── README.md
```

Các tài liệu cấu hình mạng, IAM, giá tham khảo và ghi chú hạ tầng được chuẩn bị để lưu lại thông tin phục vụ triển khai.

File `infra/setup.sh` được sử dụng để tập hợp các lệnh kiểm tra và chuẩn bị tài nguyên AWS, giúp nhóm có thể rà soát lại các thao tác đã thực hiện.

Thư mục `evidence/` được dùng để lưu ảnh chụp AWS Console và kết quả thực hiện lệnh CLI.

---

## 3. Kết quả công việc tuần 1

Sau quá trình nghiên cứu và chuẩn bị, nhóm đã đạt được các kết quả sau:

### 3.1. Kết quả nghiên cứu và thiết kế

- Tìm hiểu được sự khác biệt cơ bản giữa x86_64 và ARM64 (AWS Graviton2).
- Xác định hai loại EC2 được sử dụng trong đề tài là t3.small và t4g.small.
- Tìm hiểu cơ chế CPU Credit của các dòng EC2 burstable.
- Tìm hiểu Docker Buildx và phương pháp xây dựng Docker image đa kiến trúc.
- Xác định vai trò của ECR, S3 và CloudWatch trong kiến trúc hệ thống.
- Xây dựng phương án chạy cùng ứng dụng trên hai môi trường để so sánh công bằng.
- Hoàn thành bản thiết kế kiến trúc tổng thể làm cơ sở triển khai.

### 3.2. Kết quả chuẩn bị hạ tầng AWS

| Hạng mục              | Kết quả                 |
| --------------------- | ----------------------- |
| AWS Learner Lab       | Đã truy cập và kiểm tra |
| Region                | `us-east-1`             |
| Default VPC           | Đã kiểm tra             |
| Subnet và Route Table | Đã kiểm tra             |
| Internet Gateway      | Đã kiểm tra             |
| LabRole               | Đã kiểm tra             |
| LabInstanceProfile    | Đã kiểm tra             |
| Security Group        | Đã tạo                  |
| S3 bucket             | Đã tạo và kiểm tra      |
| Block Public Access   | Đã bật                  |
| ECR Repository        | Đã tạo và kiểm tra      |
| Project/Owner tags    | Đã gắn và kiểm tra      |
| Tệp S3 thử nghiệm     | Đã xóa sau khi kiểm tra |

---

## 4. Phân công công việc và Nhật ký thời gian (Worklog)

### 4.1. Bảng phân công công việc

| Thành viên                  | Công việc phụ trách                                                                                                                                                                                                                      |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Lê Văn Hoàng - 24110218     | Nghiên cứu hạ tầng AWS, kiểm tra VPC, Subnet, Route Table, Internet Gateway, IAM LabRole; tạo Security Group, S3 bucket, ECR Repository; cấu hình tag; chuẩn bị tài liệu network-config.md, iam-config.md, pricing.md và infra/setup.sh. |
| Võ Đỗ Hoàng Việt - 24110382 | Nghiên cứu kiến trúc ứng dụng, Docker multi-architecture, ECR và CloudWatch; chuẩn bị app-design.md, notes-container.md, compatibility-plan.md, benchmark-plan.md và README.md.                                                          |
| Cả hai                      | Thống nhất kiến trúc hệ thống, nghiên cứu x86 và ARM, xây dựng sơ đồ kiến trúc, kiểm tra chéo hạ tầng và rà soát bằng chứng.                                                                                                             |

### 4.2. Nhật ký thời gian làm việc (Worklog)

| Thành viên | Nội dung công việc                                        | Số giờ thực tế |
| ---------- | --------------------------------------------------------- | -------------: |
| Hoàng      | Nghiên cứu AWS, VPC, Subnet, Route Table và IAM           |          2 giờ |
| Hoàng      | Tạo Security Group, S3, ECR và cấu hình tag               |          3 giờ |
| Hoàng      | Chuẩn bị tài liệu hạ tầng, pricing và script              |          2 giờ |
| Việt       | Nghiên cứu Docker multi-arch, ECR và CloudWatch           |          2 giờ |
| Việt       | Thiết kế ứng dụng và kế hoạch benchmark                   |          3 giờ |
| Việt       | Chuẩn bị README, cấu trúc dự án và minh chứng             |          2 giờ |
| Cả hai     | Thống nhất kiến trúc, kiểm tra chéo và hoàn thiện báo cáo |          1 giờ |

**Tổng số giờ thực tế:** 16 giờ.

### 4.3. Công cụ AI hỗ trợ

Trong quá trình thực hiện, nhóm có sử dụng công cụ AI ChatGPT để hỗ trợ:

- Giải thích các khái niệm AWS, EC2, ECR, S3, IAM và CloudWatch.
- Hỗ trợ phân tích kiến trúc x86 và ARM Graviton.
- Hỗ trợ xây dựng và rà soát sơ đồ kiến trúc.
- Hỗ trợ giải thích và kiểm tra các lệnh AWS CLI.
- Hỗ trợ soạn thảo tài liệu kỹ thuật và báo cáo.

Các cấu hình, lệnh CLI và tài nguyên AWS được nhóm kiểm tra trong môi trường Learner Lab. Thành viên có trách nhiệm hiểu và giải thích được những nội dung đã sử dụng trong quá trình thực hiện đề tài.

---

## 5. Kết luận

Trong tuần 1, nhóm tập trung nghiên cứu kiến trúc x86 và ARM Graviton, tìm hiểu các dịch vụ AWS cần thiết, thiết kế kiến trúc tổng thể và chuẩn bị hạ tầng nền tảng trên AWS Learner Lab.

Nhóm đã xác định được hai môi trường EC2 dùng để so sánh, phương pháp xây dựng Docker image đa kiến trúc và các chỉ số cần theo dõi khi benchmark. Bên cạnh đó, nhóm đã kiểm tra VPC, Subnet, Route Table, IAM LabRole, tạo Security Group, S3 bucket và ECR Repository, đồng thời gắn tag để quản lý tài nguyên.

Những kết quả trong tuần đầu là cơ sở để nhóm chuyển sang giai đoạn triển khai ứng dụng và thực nghiệm.

Trong tuần 2, nhóm dự kiến tiếp tục:

- Hoàn thiện Web API và Data Processing Job.
- Xây dựng Docker image hỗ trợ cả `linux/amd64` và `linux/arm64`.
- Push image lên Amazon ECR.
- Khởi chạy EC2 t3.small và t4g.small.
- Triển khai và kiểm tra ứng dụng trên cả hai môi trường.
- Kiểm tra khả năng tương thích của ứng dụng trên kiến trúc ARM64.

Nhóm sẽ tiếp tục cập nhật tài liệu, hình ảnh minh chứng và Worklog theo kết quả triển khai thực tế.
