# BẢN ĐỒ KIẾN TRÚC (ARCHITECTURE MAP)

Mỗi bản clone = **một tool**. Bản đồ này cho AI biết mỗi loại code đặt ở đâu.

```
<ten-tool>/
├── AGENTS.md                   --> Quy tắc chính cho AI (Cursor, Codex, ... đọc file này)
├── CLAUDE.md                   --> Trỏ tới AGENTS.md (cho Claude Code)
├── app.py                      --> Điểm khởi chạy: cấu hình trang + danh sách PAGES. Không viết tính năng ở đây
├── run.bat / run.sh            --> Người dùng nháy đúp để cài môi trường & mở app trên máy
├── .github/workflows/check.yml --> GitHub tự chạy check.py mỗi lần đẩy; ở repo khung: đạt thì đưa main → stable
├── .github/dependabot.yml      --> (Chỉ repo khung) mỗi tuần mở PR cập nhật thư viện; tool tự xoá file này
├── Dockerfile, .dockerignore   --> (Tuỳ chọn) đưa tool lên máy chủ bằng Coolify (cổng $PORT|8501, health /_stcore/health)
├── pyproject.toml              --> Danh sách thư viện + khoảng phiên bản (sửa bằng `uv add` / `uv remove`)
├── uv.lock                     --> Phiên bản chính xác đã khoá (uv tự sinh) — máy nào cài cũng ra cùng một bộ
├── .python-version             --> Bản Python của tool (khung quản lý; uv tự tải; Dockerfile dùng cùng bản)
├── requirements.txt            --> TỰ SINH từ uv.lock (check.py) — cho Dockerfile và cách cài dự phòng bằng pip
├── config/
│   ├── settings.py             --> get_config() đọc key; save_config() lưu key; output_dir() lấy thư mục lưu file
│   ├── .env.example            --> Danh sách TÊN biến cấu hình (lên Git)
│   └── .env                    --> Giá trị thật (KHÔNG lên Git, run.bat tự tạo từ file mẫu)
├── src/
│   ├── pages/                  --> Mỗi file = 1 màn hình, đăng ký trong PAGES ở app.py
│   │   └── home.py             --> Màn hình chính (thay bằng giao diện tool thật)
│   ├── components/             --> Khối giao diện dùng lại nhiều lần
│   ├── services/               --> Gọi API, xử lý dữ liệu, tạo file (không dùng widget Streamlit)
│   ├── auth/                   --> (Khung) đăng nhập APP_AUTH, require_role(), log_activity(), màn hình "Người dùng"
│   └── utils/
│       ├── state_manager.py    --> DEFAULTS (dữ liệu phiên, không phải key widget) + init_session_state()
│       ├── ui.py               --> page_header(), require_config() (thiếu key → ô nhập khoá / báo người quản lý)
│       ├── trust.py            --> (Đề xuất) thanh bên "Đã kiểm tra: 5/5 đạt" + nguồn tài liệu (data/sources.json)
│       ├── ai_client.py        --> ask_ai(): gọi AI (dịch vụ ngoài hoặc Ollama trên máy) có hạn mức chi phí
│       ├── ai_budget.py        --> Hạn mức AI_DAILY_LIMIT_USD, sổ chi phí outputs/ai_usage/, ai_usage_caption()
│       ├── privacy.py          --> anonymize() / anonymize_table(): ẩn danh trước khi gửi ra ngoài
│       ├── data_sources.py     --> read_google_sheet() — nguồn khác xem rules/data_sources.md
│       ├── documents.py        --> (Đề xuất) điền mẫu Word, xuất hàng loạt .zip, sang PDF — rules/documents.md
│       ├── notify.py           --> (Đề xuất) gửi email / Telegram / webhook — rules/automation.md
│       └── jobs.py             --> (Đề xuất) job_panel(): lần chạy gần nhất + nút Chạy ngay
├── scripts/
│   ├── bootstrap.py            --> Chuẩn bị máy sau khi cài thư viện
│   ├── check.py                --> Kiểm tra cú pháp, soát quy tắc, mở thử mọi màn hình (bắt buộc trước khi bàn giao)
│   ├── expect.py               --> Viết scripts/verify_<ten>.py ngắn gọn (Case, run_cases) + ghi kết quả cho tool hiện
│   ├── run_job.py              --> (Đề xuất) chạy việc định kỳ src/jobs/<ten>.py, ghi kết quả, báo lỗi (JOB_ALERT)
│   ├── doctor.py               --> "Bác sĩ tool": khám check.py, thư viện cũ, model AI, khung mới (skill maintaining-tool)
│   ├── update_base.py          --> Tách tool khỏi repo khung (--init), kiểm tra / gộp bản mới của khung (--apply)
│   ├── restore_version.py      --> Liệt kê bản đã lưu / đưa phần của tool về bản cũ (AGENTS.md mục 8)
│   ├── save_key.py             --> Ghi 1 khoá vào config/.env mà AI không cần mở file đó
│   ├── uv_lock.py              --> Giữ uv.lock / requirements.txt khớp pyproject.toml; Dockerfile khớp .python-version
│   └── code_rules.py           --> Các luật soát code check.py dùng (thiếu timeout, file_uploader thiếu type...)
├── contexts/
│   ├── rules/                  --> Quy chuẩn cố định (file này, coding, security, environment_setup, deploy_coolify,
│   │                               ai_in_tool, data_sources, team_sharing, documents, automation)
│   ├── features/               --> project_overview.md + feature_log.md (AI cập nhật cho tool) + health_log.md (doctor.py ghi)
│   └── base_changelog.md       --> Nhật ký thay đổi của khung (chỉ người bảo trì khung ghi)
├── data/                       --> Dữ liệu tĩnh / dữ liệu mẫu
├── outputs/                    --> File tool sinh ra (KHÔNG lên Git)
├── .streamlit/config.toml      --> Tự reload khi lưu code, giới hạn upload, theme
├── .agents/skills/<ten>/SKILL.md --> Skill của khung (BẢN GỐC — sửa ở đây): researching-before-building, verifying-tool-results, updating-from-base, maintaining-tool
├── .claude/settings.json       --> Quyền cho Claude Code: cho sẵn lệnh an toàn, hỏi trước khi push / xoá, chặn đọc config/.env
├── .claude/skills/<ten>/       --> Bản chép cho Claude Code, bootstrap.py tự chép đè từ .agents/skills (cùng lên Git)
│                                   developing-with-streamlit ở cả 2 nơi do bootstrap.py chép từ thư viện (KHÔNG lên Git)
└── .gitattributes              --> Giữ CRLF cho .bat, LF cho .sh
```

## Luồng khi thêm tính năng
1. Logic → `src/services/<ten>_service.py`
2. Giao diện → `src/pages/<ten>.py` (khối dùng lại → `src/components/`)
3. Màn hình mới → thêm `st.Page(...)` vào `PAGES` trong `app.py`
4. Dữ liệu phiên mới (kết quả, job id) → thêm vào `DEFAULTS` trong `src/utils/state_manager.py`
5. Key/API mới → thêm `TEN_KEY=` (để trống) vào `config/.env.example` (tự chép sang `.env`); màn hình gọi `require_config("TEN_KEY", ...)`; thư viện mới → `uv add "ten"`
6. Chạy `scripts/check.py` → xác thực luồng chính (skill `verifying-tool-results`) → ghi `contexts/features/feature_log.md`
