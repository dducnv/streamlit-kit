# NHẬT KÝ TÍNH NĂNG (FEATURE LOG)

Mỗi lần AI viết xong hoặc sửa một tính năng, AI THÊM MỘT MỤC MỚI vào cuối file này.
Dùng đường dẫn tương đối (vd `src/pages/home.py`), không dùng đường dẫn tuyệt đối của máy.

Mẫu một mục:
```
## [YYYY-MM-DD] Tên tính năng
- Mục tiêu: ...
- File đã tạo/sửa: ...
- Session state mới: `ten_key` (kiểu, ý nghĩa)
- Cấu hình cần có: `TEN_KEY` trong config/.env (nếu có)
```

---

## [2026-12-01] Khung tool trống (Starter Kit)

- Mục tiêu: Khung một-tool-mỗi-clone, chạy 1-click trên Windows/macOS, AI tự thiết lập môi trường.
- File chính: `app.py` (PAGES), `src/pages/home.py`, `config/settings.py`, `src/utils/state_manager.py`, `src/utils/ui.py`, `scripts/bootstrap.py`, `scripts/check.py`.
- Trang ví dụ: `src/pages/example_utm.py` + `src/services/example_utm_service.py` (tạo link UTM) — gỡ khỏi menu khi bắt đầu tool thật.
- Session state: `example_utm_result` (DataFrame | None, kết quả tạo link hàng loạt của trang ví dụ).
