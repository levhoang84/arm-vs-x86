# Báo cáo kiểm tra tương thích x86 và ARM

## 1. Mục đích

Ghi nhận khả năng chạy cùng ứng dụng container trên EC2 x86_64 và ARM64. Phân biệt rõ kiểm tra đã có bằng chứng với các workload chưa thực hiện.

## 2. Môi trường

| Nội dung             | x86                   | ARM                   |
| -------------------- | --------------------- | --------------------- |
| EC2                  | `t3.small`            | `t4g.small`           |
| Instance ID          | `i-093034d1f131e60e3` | `i-0e185a40438c39ac6` |
| Runtime architecture | `x86_64`              | `aarch64`             |
| Docker platform      | `linux/amd64`         | `linux/arm64`         |
| Python               | `3.12.16`             | `3.12.16`             |
| ECR image            | `arm-vs-x86-app:v1`   | `arm-vs-x86-app:v1`   |

## 3. Kết quả kiểm tra

| Hạng mục                | x86                | ARM                 | Kết quả                      |
| ----------------------- | ------------------ | ------------------- | ---------------------------- |
| Pull cùng image tag     | Có                 | Có                  | Đạt                          |
| ECR manifest platform   | `linux/amd64`      | `linux/arm64`       | Đạt; có ảnh inspect manifest |
| Docker container        | Chạy               | Chạy                | Đạt                          |
| `/health`               | HTTP 200, `x86_64` | HTTP 200, `aarch64` | Đạt                          |
| `/hash?n=200000`        | HTTP 200           | HTTP 200            | Digest giống nhau            |
| `/matrix?size=120`      | HTTP 200           | HTTP 200            | Checksum giống nhau          |
| Processing Job `job.py` | Chưa có output     | Chưa có output      | Chưa xác nhận                |
| Restart sau Stop/Start  | Chưa có output     | Chưa có output      | Chưa xác nhận                |

Digest `/hash`:

```text
9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2
```

Checksum `/matrix`:

```text
e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549
```

## 4. Lỗi tương thích

Trong phạm vi `/health`, `/hash` và `/matrix` đã kiểm tra, chưa ghi nhận lỗi chặn triển khai trên một trong hai kiến trúc. Không diễn giải điều này thành xác nhận toàn bộ ứng dụng hoặc Processing Job đã tương thích hoàn toàn.

Các lỗi `exec format error`, `no matching manifest for linux/arm64`, thiếu system headers và QEMU timeout là tình huống tham khảo, không phải lỗi thực tế đã ghi nhận trong lần triển khai này.

## 5. Minh chứng

- `evidence/week2/buildx-multiarch-push.png`
- `evidence/week2/ecr-multiarch-manifest.png`
- `evidence/week2/t3-container-health.png`
- `evidence/week2/t4g-container-health.png`
- `evidence/week2/t3-compute-api.png`
- `evidence/week2/t4g-compute-api.png`

## 6. Kết luận

Image index có cả amd64 và arm64; container và ba endpoint đã kiểm thử chạy được trên hai EC2. Hai workload tính toán trả cùng kết quả. Processing Job và hành vi sau Stop/Start vẫn cần kiểm thử riêng.
