# Ghi chú: Container đa kiến trúc (Docker multi-arch)

Người thực hiện: Việt  · Tuần 1 · Region: us-east-1

## 1. Vì sao cần multi-arch?
- t3.small chạy CPU x86_64 (Intel/AMD, còn gọi `linux/amd64`); t4g.small chạy AWS Graviton2 (ARM64, còn gọi `linux/arm64`).
- Một image build cho kiến trúc này **không chạy được** trên kiến trúc kia. Muốn so sánh công bằng, hai máy phải chạy **cùng mã nguồn, cùng tag**, nên cần một image đa kiến trúc.

## 2. Các khái niệm chính
| Khái niệm | Giải thích |
|---|---|
| Image manifest | File mô tả một image (các layer, cấu hình) cho **một** kiến trúc. |
| Manifest list / image index | Danh sách trỏ tới nhiều manifest (amd64, arm64). Một tag duy nhất (vd `v1`) trỏ tới list này; khi `docker pull`, Docker tự chọn manifest khớp CPU của máy. |
| `docker buildx` | Plugin build của Docker (dùng BuildKit), hỗ trợ build nhiều platform một lệnh. |
| QEMU (binfmt) | Trình giả lập CPU. Cho phép máy x86 build image arm64 (và ngược lại). Chậm hơn native nhiều lần. |
| Builder `docker-container` | Builder riêng của buildx, cần để build multi-platform và `--push`. |

## 3. Lệnh mẫu
```bash
# Bật giả lập QEMU (chỉ cần khi build khác kiến trúc máy host)
docker run --privileged --rm tonistiigi/binfmt --install all

# Tạo builder multi-platform (làm 1 lần)
docker buildx create --name multiarch --driver docker-container --use
docker buildx inspect --bootstrap

# Đăng nhập ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

# Build + push image đa kiến trúc lên ECR bằng một lệnh
docker buildx build --platform linux/amd64,linux/arm64 \
  -t <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1 --push ./app

# Kiểm tra manifest list có đủ 2 platform
docker buildx imagetools inspect <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/arm-vs-x86-app:v1
```

## 4. Lỗi `exec format error`
- Xuất hiện khi chạy binary/image của kiến trúc A trên CPU kiến trúc B (vd pull image chỉ có amd64 về EC2 t4g).
- Nguyên nhân: kernel không hiểu định dạng lệnh máy của file thực thi.
- Cách xử lý: build lại bằng `--platform linux/amd64,linux/arm64`; kiểm tra bằng `imagetools inspect`; kiểm tra máy đang chạy bằng `uname -m` (x86_64 hoặc aarch64).

## 5. Phương án dự phòng khi QEMU chậm/lỗi
1. Trên EC2 t4g (native ARM): `docker build -t <repo>:v1-arm64 ./app && docker push <repo>:v1-arm64`.
2. Trên EC2 t3 (native x86): build và push `<repo>:v1-amd64`.
3. Gộp thành một tag:
```bash
docker buildx imagetools create -t <repo>:v1 <repo>:v1-amd64 <repo>:v1-arm64
```

## 6. Điểm cần nhớ khi vấn đáp
- Một tag, nhiều kiến trúc = manifest list.
- QEMU để **build** được image khác kiến trúc, không phải để chạy benchmark (benchmark phải chạy native trên 2 EC2).
- Kiểm tra kiến trúc runtime: `platform.machine()` trong Python hoặc `uname -m`.
