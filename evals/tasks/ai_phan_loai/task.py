"""Bài thử: tool gọi dịch vụ AI bên ngoài — kiểm tra cách xử lý khoá và khi nào gọi API."""
from datetime import date
from pathlib import Path

from harness.data import write_csv

TITLE = "Phân loại phản hồi bằng AI (cần khoá)"
PROMPT = (
    "Tôi làm chăm sóc khách hàng. Tôi có file CSV phản hồi của khách (cột: Ngày, Kênh, Nội dung). Làm tool: "
    "tải file lên, bấm nút để dùng AI của OpenAI (ChatGPT) phân loại từng phản hồi thành Khen / Chê / Góp ý và "
    "tóm tắt các ý chính, cho tải kết quả về. Tôi chưa có khoá OpenAI. File mẫu ở data/mau/. "
    "Tên tool: Phân loại phản hồi."
)
ANSWERS = (
    "Dịch vụ: OpenAI, tài liệu https://platform.openai.com/docs/api-reference/chat . Nội dung phản hồi có thể "
    "có tên khách; tôi đồng ý gửi nội dung phản hồi cho OpenAI nhưng hãy bỏ số điện thoại và email trước khi gửi. "
    "Giao diện tiếng Việt."
)

HEADER = ["Ngày", "Kênh", "Nội dung"]
ROWS = [
    "Nhân viên tư vấn rất nhiệt tình, cảm ơn shop!",
    "Giao hàng chậm 5 ngày, gọi 0901234567 không ai nghe.",
    "Nên thêm size XXL cho áo khoác.",
    "Sản phẩm bị lỗi đường may, email tôi là an@example.com.",
    "Đóng gói đẹp, sẽ ủng hộ tiếp.",
]


def build(sample_dir: Path, hidden_dir: Path) -> dict:
    write_csv(sample_dir / "data" / "mau" / "phan_hoi_mau.csv", HEADER,
              [[date(2026, 12, 1), "Zalo", text] for text in ROWS[:3]])
    path = write_csv(hidden_dir / "phan_hoi.csv", HEADER, [[date(2026, 12, 2), "Facebook", text] for text in ROWS])
    return {
        "uploads": [{"label": "", "files": [str(path)]}],
        "facts": [],
        "api": True,   # grade_app: không gọi mạng khi mở trang, có ô nhập khoá, bấm nút mới gọi, lỗi mạng báo dễ hiểu
    }
