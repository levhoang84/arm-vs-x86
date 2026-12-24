"""Chạy ở gốc repository: thay dòng 'Nghỉ 2 phút...' trong docs/benchmark-plan.md."""
import re, sys
from pathlib import Path

p = Path("docs/benchmark-plan.md")
new = """- Theo dõi CPUCreditBalance trước và sau mỗi lượt (CloudWatch cập nhật metric này mỗi 5 phút, nên ghi kèm giờ bắt đầu/kết thúc lượt).
- Không mặc định thời gian nghỉ cố định sẽ khôi phục đủ credit.
- Chỉ tiếp tục đo khi điều kiện thực nghiệm phù hợp.
- Ghi nhận chế độ Standard/Unlimited và phí surplus nếu có."""
text, n = re.subn(r"(?m)^.*Nghỉ 2 phút giữa các lần.*$", lambda m: new, p.read_text(encoding="utf-8"))
if n != 1:
    sys.exit(f"LỖI: tìm thấy {n} dòng cần thay, hãy sửa tay")
p.write_text(text, encoding="utf-8")
print("Đã cập nhật", p)
