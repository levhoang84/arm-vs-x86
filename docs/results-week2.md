# Kết quả triển khai và kiểm thử chức năng Tuần 2

> Chỉ điền kết quả thật trên EC2. Số liệu hiệu năng và chi phí thuộc [Tuần 3](results-week3.md).

## Thông tin triển khai
| Mục | Giá trị |
|---|---|
| Ngày, giờ (UTC) | |
| Account ID, Region | |
| Image digest (`imagetools inspect`) | |
| Instance ID t3.small / t4g.small | |

## Kiểm tra tính đúng (hai máy phải giống nhau)
| Kết quả | Giá trị tham chiếu (chạy thử trên x86) | x86 | ARM |
|---|---|---|---|
| digest `/hash?n=200000` | `9253e70acaf75ec291a24487e810d83197c746af1c28e92baef96dc9dd71ffd2` | | |
| checksum `/matrix?size=120` | `e3bf177ce363e4d98b5b08bb4b45bea12dca1d6c7a0412a1e66a9651cda99549` | | |

## Kiểm thử chức năng (ghi Đạt / Không đạt và tên ảnh minh chứng)
| Hạng mục | t3.small | t4g.small | Minh chứng |
|---|---|---|---|
| Image pull đúng kiến trúc | | | |
| `/health` trả đúng `machine` | | | |
| `/hash`, `/matrix` | | | |
| `job.py --rounds 2` | | | |
| Gunicorn 2 worker, 1 thread | | | |
| Giới hạn 2 CPU, 1 GB RAM | | | |
| `docker logs` không có lỗi | | | |
| Gọi API qua private IP | | | |
| Container tự chạy lại sau Stop/Start | | | |
| CloudWatch có metric cơ bản | | | |
| Dữ liệu đã lưu trên S3 | | | |

## Nhận xét
(Viết sau khi kiểm thử.)
