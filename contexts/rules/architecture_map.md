# BẢN ĐỒ KIẾN TRÚC (ARCHITECTURE MAP)

Mỗi bản clone = **một tool**. Bản đồ này cho AI biết mỗi loại code đặt ở đâu.

```
<ten-tool>/
├── AGENTS.md                   --> Quy tắc chính cho AI (Cursor, Codex, ... đọc file này)
├── CLAUDE.md                   --> Trỏ tới AGENTS.md (cho Claude Code)
├── app.py                      --> Điểm khởi chạy: cấu hình trang + danh sách PAGES. Không viết tính năng ở đây
├── run.bat / run.sh            --> Người dùng nháy đúp để cài môi trường & mở app trên máy
├── Dockerfile, .dockerignore   --> Coolify build & chạy tool (cổng $PORT|8501, health /_stcore/health)
├── DEPLOY-COOLIFY.md           --> Hướng dẫn deploy cho người dùng
├── requirements.txt            --> Thư viện, luôn kèm khoảng phiên bản
├── config/
│   ├── settings.py             --> get_config() đọc key; save_config() lưu key; output_dir() lấy thư mục lưu file
│   ├── .env.example            --> Danh sách TÊN biến cấu hình (lên Git)
│   └── .env                    --> Giá trị thật (KHÔNG lên Git, run.bat tự tạo từ file mẫu)
├── src/
│   ├── pages/                  --> Mỗi file = 1 màn hình, đăng ký trong PAGES ở app.py
│   │   └── home.py             --> Màn hình chính (thay bằng giao diện tool thật)
│   ├── components/             --> Khối giao diện dùng lại nhiều lần
│   ├── services/               --> Gọi API, xử lý dữ liệu, tạo file (không dùng widget Streamlit)
│   └── utils/
│       ├── state_manager.py    --> DEFAULTS (dữ liệu phiên, không phải key widget) + init_session_state()
│       └── ui.py               --> page_header(), require_config() (thiếu key → ô nhập khoá / báo quản trị viên)
├── scripts/
│   ├── bootstrap.py            --> Chuẩn bị máy sau khi cài thư viện
│   └── check.py                --> Kiểm tra cú pháp + mở thử mọi màn hình (bắt buộc trước khi bàn giao)
├── contexts/
│   ├── rules/                  --> Quy chuẩn cố định (file này, coding, security, environment_setup)
│   └── features/               --> project_overview.md + feature_log.md (AI cập nhật)
├── data/                       --> Dữ liệu tĩnh / dữ liệu mẫu
├── outputs/                    --> File tool sinh ra (KHÔNG lên Git)
├── .streamlit/config.toml      --> Tự reload khi lưu code, giới hạn upload, theme
├── .claude/skills/, .agents/skills/  --> Skill Streamlit do bootstrap.py chép vào (KHÔNG lên Git)
└── .gitattributes              --> Giữ CRLF cho .bat, LF cho .sh
```

## Luồng khi thêm tính năng
1. Logic → `src/services/<ten>_service.py`
2. Giao diện → `src/pages/<ten>.py` (khối dùng lại → `src/components/`)
3. Màn hình mới → thêm `st.Page(...)` vào `PAGES` trong `app.py`
4. Dữ liệu phiên mới (kết quả, job id) → thêm vào `DEFAULTS` trong `src/utils/state_manager.py`
5. Key/API mới → thêm `TEN_KEY=` (để trống) vào `config/.env.example` (tự chép sang `.env`); màn hình gọi `require_config("TEN_KEY", ...)`; thư viện mới → `requirements.txt`
6. Chạy `scripts/check.py` → ghi `contexts/features/feature_log.md`
