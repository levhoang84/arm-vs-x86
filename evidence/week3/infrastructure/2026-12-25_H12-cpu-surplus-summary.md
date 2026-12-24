# H12 – Kiểm tra CPU Surplus Credits

**Ngày kiểm tra:** 2026-12-25
**AWS Region:** `us-east-1`
**Khoảng thời gian truy vấn:** 2026-12-24T00:00:00Z – 2026-12-25T00:00:00Z
**CloudWatch Period:** 300 giây (5 phút)

## 1. Mục tiêu

Kiểm tra hai chỉ số CloudWatch liên quan đến CPU Surplus Credits trên hai máy EC2 benchmark để xác định có phát sinh số dư CPU credit vượt mức hoặc khoản phí surplus credit trong khoảng thời gian truy vấn hay không.

## 2. Các máy EC2 được kiểm tra

| Kiến trúc | Instance ID | Instance type |
|---|---|---|
| x86 | `i-093034d1f131e60e3` | `t3.small` |
| ARM | `i-0e185a40438c39ac6` | `t4g.small` |

Cả hai instance được cấu hình chế độ CPU Credit `Unlimited`.

## 3. Chỉ số CloudWatch

Hai chỉ số được truy vấn:

- `CPUSurplusCreditBalance`
- `CPUSurplusCreditsCharged`

Kết quả của cả hai instance:

| Kiến trúc | Metric | Average | Maximum |
|---|---|---:|---:|
| x86 | CPUSurplusCreditBalance | 0.0 | 0.0 |
| x86 | CPUSurplusCreditsCharged | 0.0 | 0.0 |
| ARM | CPUSurplusCreditBalance | 0.0 | 0.0 |
| ARM | CPUSurplusCreditsCharged | 0.0 | 0.0 |

Các datapoint trả về đều có giá trị `0.0` (đơn vị `Count`).

## 4. Nhận xét

Trong khoảng thời gian truy vấn, các datapoint CloudWatch trả về không ghi nhận CPU surplus credit balance hoặc CPU surplus credits charged trên cả hai instance.

Vì vậy, dữ liệu quan sát được không cho thấy phát sinh CPU surplus credits charged trong khoảng thời gian kiểm tra.

## 5. Giới hạn

- Kết quả chỉ phản ánh khoảng thời gian và các datapoint CloudWatch đã truy vấn.
- Đây không phải hóa đơn AWS và không xác nhận tổng chi phí thực tế của tài khoản bằng 0.
- Không thể dùng kết quả này để khẳng định các khoảng thời gian khác không phát sinh chi phí CPU surplus.
- Các chi phí EC2, EBS và dịch vụ AWS khác vẫn cần được xem xét riêng.

## 6. Evidence

Các dữ liệu JSON gốc được lưu tại:

- `2026-12-25_H12-x86-CPUSurplusCreditBalance.json`
- `2026-12-25_H12-x86-CPUSurplusCreditsCharged.json`
- `2026-12-25_H12-arm-CPUSurplusCreditBalance.json`
- `2026-12-25_H12-arm-CPUSurplusCreditsCharged.json`
