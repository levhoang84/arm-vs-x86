# Báo cáo và nhật ký kiểm tra tương thích x86 và ARM

## 1. Mục đích

Tài liệu này ghi nhận quá trình kiểm tra khả năng tương thích của ứng dụng trên hai kiến trúc CPU x86 và ARM.

Các nội dung kiểm tra bao gồm:
- Kiểm tra Docker image đúng kiến trúc.
- Kiểm tra các API `/health`, `/hash`, `/matrix`.
- Kiểm tra Processing Job.
- Kiểm tra Python dependencies.
- So sánh digest và checksum giữa hai kiến trúc.
- Kiểm tra khả năng tự khởi động lại của container sau khi EC2 Stop/Start.
- Ghi nhận lỗi phát sinh, nguyên nhân và cách xử lý.

## 2. Thông tin môi trường kiểm tra

| Nội dung | Giá trị |
|---|---|
| Docker image | arm-vs-x86-app:v1 |
| Build platform | linux/amd64, linux/arm64 |
| Kiến trúc x86 | x86_64 |
| Kiến trúc ARM | aarch64 |
| Python | 3.12 |
| Framework | Flask 3.0.3 |
| Gunicorn | 23.0.0 |
| EC2 x86 | t3.small |
| EC2 ARM | t4g.small |

## 3. Bảng kiểm tra tương thích

| STT | Hạng mục | x86_64 | aarch64 | Kết quả đối chiếu | Minh chứng |
|---|---|---|---|---|---|
| 1 | Docker image đúng kiến trúc | Chưa kiểm tra | Chưa kiểm tra | | |
| 2 | API `/health` | Chưa kiểm tra | Chưa kiểm tra | | |
| 3 | API `/hash` | Chưa kiểm tra | Chưa kiểm tra | | |
| 4 | API `/matrix` | Chưa kiểm tra | Chưa kiểm tra | | |
| 5 | Processing Job | Chưa kiểm tra | Chưa kiểm tra | | |
| 6 | Python dependencies | Chưa kiểm tra | Chưa kiểm tra | | |
| 7 | Digest/checksum | Chưa kiểm tra | Chưa kiểm tra | | |
| 8 | Tự khởi động lại sau Stop/Start | Chưa kiểm tra | Chưa kiểm tra | | |

**Quy ước trạng thái:**
- Chưa kiểm tra: Chưa thực hiện kiểm thử.
- Đạt: Kiểm thử thành công.
- Không đạt: Kiểm thử thất bại.
- Cần xử lý: Phát hiện vấn đề và chưa khắc phục xong.

## 4. Tổng hợp lỗi tương thích

| STT | Lỗi phát hiện | Kiến trúc | Nguyên nhân | Cách xử lý | Kết quả |
|---|---|---|---|---|---|
| 1 | Chưa có dữ liệu | | | | |

Cập nhật bảng này khi phát hiện lỗi trong quá trình build image, triển khai hoặc kiểm thử ứng dụng.

Nếu không phát hiện lỗi, ghi rõ: Không phát hiện lỗi tương thích trong phạm vi kiểm thử đã thực hiện.

## 5. Nhật ký lỗi tương thích chi tiết

Ghi nhận theo thứ tự thời gian khi phát sinh lỗi trong quá trình thực hiện Tuần 2.

| STT | Ngày | Hiện tượng | Nguyên nhân | Cách xử lý | Ảnh hưởng |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |

**Một số lỗi có thể gặp trong quá trình triển khai:**

| Lỗi | Ý nghĩa |
|---|---|
| `exec format error` | Image không phù hợp với kiến trúc CPU đang chạy hoặc cấu hình thực thi sai. |
| `no matching manifest for linux/arm64` | Image không có manifest phù hợp với kiến trúc ARM64. |
| pip biên dịch từ source rất lâu | Thư viện chưa có wheel phù hợp hoặc cần biên dịch từ mã nguồn. |
| Missing system headers | Thiếu thư viện hoặc header hệ thống cần thiết khi cài dependencies. |
| QEMU build chậm/timeout | Quá trình build mô phỏng kiến trúc khác bị chậm hoặc vượt thời gian cho phép. |

Lưu ý: Đây là các lỗi tham khảo, không phải lỗi đã được phát hiện trong dự án. Chỉ ghi vào nhật ký khi lỗi thực sự xảy ra.

## 6. Minh chứng kiểm thử

Lưu ảnh chụp và thông tin liên quan đến quá trình kiểm tra trong thư mục `evidence/`.

Các minh chứng cần thu thập:

| STT | Minh chứng | Nội dung |
|---|---|---|
| 1 | Docker Buildx | Kết quả build AMD64 và ARM64 |
| 2 | ECR Manifest | Xác nhận image hỗ trợ hai kiến trúc |
| 3 | EC2 x86 | Kết quả chạy ứng dụng trên t3.small |
| 4 | EC2 ARM | Kết quả chạy ứng dụng trên t4g.small |
| 5 | API Testing | Kết quả kiểm tra ba API |
| 6 | Processing Job | Kết quả chạy job trên hai kiến trúc |
| 7 | Docker Logs | Log khởi động và hoạt động của container |
| 8 | CloudWatch | Metrics cơ bản của hai máy EC2 |

Đường dẫn lưu minh chứng:

`evidence/`

## 7. Kết luận

Chưa đưa ra kết luận về khả năng tương thích giữa x86 và ARM cho đến khi hoàn thành kiểm thử thực tế trên cả hai kiến trúc.

Sau khi kiểm thử, cần đánh giá:
- Docker image có chạy đúng kiến trúc CPU hay không.
- Các API và Processing Job có hoạt động bình thường trên cả hai máy hay không.
- Kết quả digest và checksum có giống nhau hay không.
- Các dependencies có tương thích với cả AMD64 và ARM64 hay không.
- Container có hoạt động ổn định sau khi EC2 Stop/Start hay không.

Kết quả cuối cùng sẽ được cập nhật dựa trên dữ liệu kiểm thử và minh chứng thực tế trong Tuần 2.