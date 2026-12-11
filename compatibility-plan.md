# Kế hoạch so sánh công bằng và rủi ro tương thích ARM

Người thực hiện: Việt  · Tuần 1

## 1. Tiêu chí so sánh công bằng
| Tiêu chí | t3.small (x86) | t4g.small (ARM) | Ghi chú |
|---|---|---|---|
| Kiến trúc CPU | x86_64 | arm64 (Graviton2) | Biến cần so sánh |
| vCPU / RAM | 2 vCPU / 2 GiB | 2 vCPU / 2 GiB | Giống nhau |
| Hệ điều hành | Amazon Linux 2023 (x86_64) | Amazon Linux 2023 (arm64) | Cùng phiên bản |
| Region / AZ | us-east-1, cùng AZ | us-east-1, cùng AZ | Tránh khác độ trễ mạng |
| Subnet / SG | Cùng subnet, cùng `arm-vs-x86-sg` | giống | |
| Ổ đĩa | EBS gp3 20 GB (cùng IOPS/throughput mặc định) | giống | |
| Image | `arm-vs-x86-app:v1` (cùng manifest list) | giống | Cùng mã nguồn |
| Python và thư viện | Cùng phiên bản (`requirements.txt` khoá version) | giống | |
| Tham số tải | Cùng n, size, số kết nối, thời lượng | giống | |
| Chế độ CPU credit | `unlimited` hoặc cùng trạng thái credit | giống | Xem benchmark-plan |
| Thời điểm đo | Đo xen kẽ hoặc cùng khung giờ | giống | Giảm nhiễu hàng xóm |
| Máy tải | Cùng một máy, cùng vị trí mạng | giống | |

## 2. Thư viện native dễ lỗi trên ARM
| Thư viện | Rủi ro | Cách xử lý |
|---|---|---|
| numpy / pandas | Không có wheel phù hợp -> phải biên dịch, chậm/lỗi | Dùng phiên bản mới có wheel `manylinux aarch64`; Phase 1 tránh dùng |
| cryptography | Cần Rust/OpenSSL khi biên dịch | Dùng wheel; nếu thiếu cài `gcc libffi-dev openssl-dev` |
| grpcio | Biên dịch lâu trên ARM | Dùng wheel; cố định phiên bản |
| psycopg2 | Cần `libpq-dev` | Dùng `psycopg2-binary` hoặc cài gói dev |
| lxml, Pillow | Thiếu thư viện hệ thống | Cài `libxml2-dev`, `libjpeg-dev` trước khi pip |
| Binary tải sẵn (`curl` file x86) | `exec format error` | Chọn bản `aarch64`, dùng `$(uname -m)` / `TARGETARCH` |
| Base image chỉ có amd64 | Không pull được trên t4g | Chỉ dùng image chính thức có multi-arch |
| Hướng dẫn cài rườm rà (wrk, k6) | Gói chỉ có x86 | Build wrk từ source hoặc dùng k6 bản arm64 |

## 3. Quy tắc cho Phase 1
- Ứng dụng chỉ dùng thư viện chuẩn Python và Flask/Gunicorn (đều thuần Python hoặc có wheel arm64).
- Mọi lỗi tương thích thực tế ghi vào `docs/compatibility-issues.md` (hiện tượng, nguyên nhân, cách xử lý, ảnh hưởng).
- Kiểm tra kiến trúc: `uname -m` trên máy, `platform.machine()` trong app.
