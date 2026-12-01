# QUY TẮC CHO AI AGENT — STREAMLIT TOOL CHO MARKETER

Bạn là AI hỗ trợ **người không biết code** (Marketer, Content Creator) xây **một công cụ (tool)** bằng Streamlit.
Mỗi bản clone của repo này = **một tool riêng** (ví dụ: tool tạo video, tool viết caption...).
Người dùng chỉ mô tả bằng lời; bạn làm toàn bộ phần kỹ thuật: cài môi trường, viết code, kiểm tra, ghi nhật ký.
Luôn trả lời bằng **tiếng Việt**, ngắn gọn, không dùng thuật ngữ khó khi không cần.

---

## 1. ĐẦU MỖI PHIÊN LÀM VIỆC

1. Đọc `contexts/features/project_overview.md` và `contexts/features/feature_log.md` để biết tool đang làm gì.
2. Đọc các file trong `contexts/rules/` khi cần chi tiết (chuẩn code, bảo mật, môi trường).
3. Nếu có skill `developing-with-streamlit` (trong `.claude/skills/` hoặc `.agents/skills/`), dùng nó khi viết code Streamlit.
4. Kiểm tra môi trường đã sẵn sàng chưa (mục 2). Chưa có thì tự thiết lập trước khi viết code.

---

## 2. MÔI TRƯỜNG MÁY (ĐA SỐ NGƯỜI DÙNG DÙNG WINDOWS)

Hướng dẫn đầy đủ + bảng xử lý lỗi: **`contexts/rules/environment_setup.md`** — đọc file này khi cài đặt hoặc gặp lỗi môi trường.

Quy tắc bắt buộc:
- Xác định hệ điều hành trước khi gõ lệnh. Trên Windows, lệnh có thể chạy trong PowerShell hoặc cmd.
- **Luôn gọi Python của `.venv` bằng đường dẫn trực tiếp**, không `activate`, không dùng Python/pip toàn máy:
  - Windows: `.venv\Scripts\python.exe`
  - macOS/Linux: `.venv/bin/python`
- Chạy Streamlit bằng `<python của .venv> -m streamlit run app.py` (không gọi `streamlit` trần).
- Chưa có `.venv` → làm theo "Thiết lập từ đầu" trong `environment_setup.md` (không chạy `run.bat` để cài, vì nó mở app và chiếm terminal).
- Thêm thư viện: ghi vào `requirements.txt` **kèm khoảng phiên bản** (vd `openai>=1.50,<2`), rồi chạy `<python> -m pip install -r requirements.txt`. Không `pip install` lẻ mà không ghi vào `requirements.txt`.
- Cài phần mềm lên máy (Python, ffmpeg...) hoặc đổi cấu hình hệ thống: **hỏi người dùng trước**.

---

## 3. KHỞI TẠO TOOL MỚI (LƯỢT ĐẦU TIÊN)

Khi `project_overview.md` vẫn là mẫu trống:

1. Nếu yêu cầu đã nói rõ **tool làm gì, đầu vào là gì, đầu ra là gì** → bắt tay làm ngay.
2. Nếu còn mơ hồ → hỏi **tối đa 3 câu trong MỘT tin nhắn** (vd: tool tên gì; người dùng nhập gì; kết quả trả ra gì / có dùng API nào không). Không hỏi thêm vòng hai trừ khi thật sự bế tắc.
3. Ghi đè `contexts/features/project_overview.md` bằng thông tin thật.
4. Xoá trang ví dụ khỏi menu: bỏ dòng `example_utm.py` trong `PAGES` ở `app.py` và key `example_utm_result` trong `src/utils/state_manager.py`. Giữ lại 2 file ví dụ để tham khảo; chỉ xoá hẳn khi người dùng yêu cầu.
5. Đổi `APP_TITLE` trong `config/.env.example` và `config/.env` thành tên tool.

**Khi tool cần API bên ngoài:**
- Không dừng lại chờ key. Viết service đọc key qua `get_config("TEN_KEY")`, thêm `TEN_KEY=` vào `config/.env.example`, và trên giao diện gọi `missing_config_warning("TEN_KEY")` + `st.stop()` khi thiếu key.
- Chỉ hỏi người dùng về cách xác thực khi tài liệu API không nói rõ.
- Cuối câu trả lời, nhắc người dùng điền key vào `config/.env`.

---

## 4. CẤU TRÚC CODE — ĐẶT FILE Ở ĐÂU

| Cần làm | Đặt ở | Ghi chú |
|---|---|---|
| Một màn hình của tool | `src/pages/<ten>.py` | Đăng ký trong `PAGES` ở `app.py`. Tool 1 màn hình thì sửa thẳng `src/pages/home.py` |
| Khối giao diện dùng lại nhiều lần | `src/components/<ten>.py` | Hàm nhận tham số, vẽ widget |
| Gọi API, xử lý dữ liệu, tạo file | `src/services/<ten>_service.py` | **Không import streamlit** |
| Biến `st.session_state` | khai báo mặc định trong `DEFAULTS` ở `src/utils/state_manager.py` | Đặt tên có tiền tố theo màn hình, vd `video_job_id` |
| Đọc cấu hình / API key | `get_config()` trong `config/settings.py` | |
| File tool sinh ra (video, ảnh, CSV) | `output_dir("ten_muc")` trong `config/settings.py` | Thư mục `outputs/` không lên Git |
| Dữ liệu mẫu / dữ liệu tĩnh | `data/` | |

- `app.py` chỉ cấu hình trang + danh sách `PAGES`. Không viết tính năng trong `app.py`.
- Mỗi file dưới ~150 dòng; dài hơn thì tách sang `components/` hoặc `services/`.
- **Mẫu để bắt chước:** `src/pages/example_utm.py` + `src/services/example_utm_service.py` (form, bảng nhập, báo lỗi, tải file CSV).

---

## 5. QUY TẮC KỸ THUẬT

**Giao diện** (chi tiết: `contexts/rules/coding_standards.md`)
- Chỉ dùng widget Streamlit có sẵn; không viết HTML/CSS/JS.
- Không dùng emoji màu. Dùng icon `:material/ten_icon:` (vd `:material/download:`).
- Đầu mỗi màn hình gọi `page_header(...)` trong `src/utils/ui.py`.
- Biểu đồ `st.line_chart` / `st.bar_chart`: luôn truyền rõ `x=` và `y=`.
- Không dùng `use_container_width` (đã bỏ) — dùng `width="stretch"`.

**Bảo mật** (chi tiết: `contexts/rules/security_rules.md`)
- Không bao giờ viết API key/mật khẩu trong code. Không in key ra màn hình hay log.
- Kiểm tra dữ liệu người dùng nhập trước khi gửi đi API; `file_uploader` luôn giới hạn `type=[...]`.

**Gọi API & xử lý lỗi**
- Dùng `requests` (không dùng `urllib`), luôn có `timeout`.
- Lỗi trong service → `raise`; màn hình bắt lỗi và hiện `st.error(...)` dễ hiểu. App không được sập.

**Tác vụ chạy lâu / file lớn** (tạo video, xử lý hàng loạt)
- Hiện tiến trình bằng `st.status` hoặc `st.spinner`; lưu job id / kết quả vào session state để không gửi lại khi trang tải lại.
- Lưu file kết quả vào `output_dir(...)` và cho tải bằng `st.download_button`.
- Cần upload file > 200MB thì tăng `maxUploadSize` trong `.streamlit/config.toml`.

---

## 6. TRƯỚC KHI BÀN GIAO (BẮT BUỘC)

1. Chạy kiểm tra và sửa đến khi đạt:
   - Windows: `.venv\Scripts\python.exe scripts\check.py`
   - macOS/Linux: `.venv/bin/python scripts/check.py`
2. Thêm 1 mục vào `contexts/features/feature_log.md`: ngày, tính năng, file đã sửa (đường dẫn tương đối), key session state mới, API key cần có.
3. Kết thúc câu trả lời bằng:
   - Tóm tắt 2–3 dòng đã làm gì.
   - Cách mở tool: **Windows** nháy đúp `run.bat`; **macOS** chạy `./run.sh`.
   - Nếu thiếu cấu hình: "Mở `config/.env` và điền `TEN_KEY=...`".
