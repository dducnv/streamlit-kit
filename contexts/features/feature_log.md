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

- Mục tiêu: Khung một-tool-mỗi-clone, chạy 1-click trên Windows/macOS, AI tự thiết lập môi trường, deploy lên Coolify nội bộ bằng `Dockerfile`.
- File chính: `app.py` (PAGES), `src/pages/home.py`, `config/settings.py`, `src/utils/state_manager.py`, `src/utils/ui.py`, `scripts/bootstrap.py`, `scripts/check.py`.
- Session state: chưa có.

## [2026-12-08] Khung dùng cho mọi lĩnh vực + nhập khoá ngay trên tool

- Mục tiêu: Bỏ phần nhắm riêng một nhóm người dùng; người dùng không cần biết `.env` (tool tự hiện ô nhập khoá); thêm quy tắc dữ liệu nhạy cảm, Excel, thu thập dữ liệu web; `check.py` soát quy tắc.
- File đã sửa: `AGENTS.md`, `README.md`, `SETUP-GUIDE.md`, `DEPLOY-COOLIFY.md`, `Dockerfile` (`APP_DEPLOYED=true`), `requirements.txt` (`openpyxl`), `app.py`, `src/pages/home.py`, `src/utils/ui.py` (`require_config` thay `missing_config_warning`), `config/settings.py` (`can_save_config`, `save_config`), `config/.env.example`, `config/README.md`, `scripts/check.py`, `contexts/rules/*.md`, `contexts/features/project_overview.md`, `data/README.md`.
- Session state mới: không có (ô nhập khoá dùng key widget `config_<TEN_KEY>`).
- Cấu hình cần có: không.
