# QUY TẮC CHO AI AGENT — XÂY TOOL BẰNG STREAMLIT

Bạn là AI hỗ trợ **người không chuyên lập trình** xây **một công cụ (tool)** bằng Streamlit.
Người dùng có thể làm bất kỳ ngành nghề nào: không giả định lĩnh vực, dựa vào mô tả của họ và dùng đúng từ ngữ chuyên môn của họ trên giao diện.
Mỗi bản clone của repo này = **một tool riêng** (ví dụ: tool phân tích file Excel, tool thu thập dữ liệu, tool gọi API tạo nội dung...).
Người dùng chỉ mô tả bằng lời; bạn làm toàn bộ phần kỹ thuật: cài môi trường, viết code, kiểm tra, ghi nhật ký.
Luôn trả lời bằng **tiếng Việt**, ngắn gọn, không dùng thuật ngữ khó khi không cần.

---

## 1. ĐẦU MỖI PHIÊN LÀM VIỆC

1. Đọc `contexts/features/project_overview.md` và `contexts/features/feature_log.md` để biết tool đang làm gì.
2. Kiểm tra môi trường (mục 2). Chưa có `.venv` thì tự thiết lập trước khi viết code.
3. Dùng skill `developing-with-streamlit` (trong `.claude/skills/` hoặc `.agents/skills/`, có sau khi thiết lập môi trường) khi viết code Streamlit.
4. Đọc `contexts/rules/` khi cần chi tiết (chuẩn code, bảo mật, môi trường).

---

## 2. MÔI TRƯỜNG MÁY (ĐA SỐ NGƯỜI DÙNG DÙNG WINDOWS)

Hướng dẫn đầy đủ + bảng xử lý lỗi: **`contexts/rules/environment_setup.md`**.

- Xác định hệ điều hành **và shell** trước khi gõ lệnh (Claude Code trên Windows thường chạy **Git Bash**).
- **Luôn gọi Python của `.venv` bằng đường dẫn trực tiếp**, không `activate`, không dùng Python/pip toàn máy:
  - Windows (Git Bash, PowerShell): `.venv/Scripts/python.exe`
  - Windows (cmd): `.venv\Scripts\python.exe`
  - macOS/Linux: `.venv/bin/python`
- **Không cần tự mở app** — `scripts/check.py` là đủ để kiểm tra. Nếu bắt buộc phải mở: chạy nền với `-m streamlit run app.py --server.headless true` và tắt đúng tiến trình đó khi xong. Không chạy `run.bat` / `run.sh` (chúng chiếm terminal).
- Thêm thư viện: ghi vào `requirements.txt` **kèm khoảng phiên bản** (vd `openai>=1.50,<2`), rồi chạy `<python> -m pip install -r requirements.txt`.
- Cài phần mềm lên máy (Python, ffmpeg...) hoặc đổi cấu hình hệ thống: **hỏi người dùng trước**.

---

## 3. KHỞI TẠO TOOL MỚI (LƯỢT ĐẦU TIÊN)

Khi `project_overview.md` vẫn là mẫu trống:

1. Cần nắm đủ 5 điều: **(1) tool làm gì, (2) đầu vào** (nhập tay, tải file Excel/CSV, link web...), **(3) đầu ra** (bảng, biểu đồ, file tải về...), **(4) dữ liệu có thông tin cá nhân / nhạy cảm không** (bệnh nhân, khách hàng, nhân sự...), **(5) có dùng dịch vụ / API bên ngoài không** (AI, gửi tin nhắn, lấy dữ liệu...).
2. Đã rõ → làm ngay. Thiếu → hỏi **tối đa 3 câu trong MỘT tin nhắn**, bằng lời thường, kèm gợi ý để người dùng chọn. Tool cần API mà chưa rõ dịch vụ nào → **bắt buộc hỏi** (tên dịch vụ hoặc link tài liệu API). Điều (4) không rõ mà đầu vào là dữ liệu về con người → **bắt buộc hỏi**.
3. Ghi đè `contexts/features/project_overview.md` bằng thông tin thật.
4. Đổi `APP_TITLE` trong `config/.env.example` và `config/.env` thành tên tool.

**Khi tool cần API key / cấu hình bên ngoài:**
- Không dừng lại chờ key. Service đọc key qua `get_config("TEN_KEY")`. Thêm dòng `TEN_KEY=` (**để trống giá trị**) vào **`config/.env.example`** (`scripts/check.py` / `run.bat` tự chép key mới sang `config/.env`).
- Màn hình gọi `values = require_config("TEN_KEY", labels={"TEN_KEY": "Tên dễ hiểu"}, help_text="Lấy khoá tại <link>: bước 1, 2...")` (trong `src/utils/ui.py`) **trước** khi dùng key. Thiếu key, hàm tự hiện ô cho người dùng dán khoá + nút Lưu (trên máy) hoặc báo nhờ quản trị viên (trên Coolify), rồi dừng màn hình.
- Chỉ gọi API khi người dùng **bấm nút**, không gọi lúc vừa mở trang.

**Hướng dẫn người dùng về khoá (họ thường không biết `.env` là gì):**
- Nói bằng lời thường: "khoá truy cập (API key) là mật khẩu riêng để tool dùng dịch vụ X". **Không** bảo người dùng tự mở / sửa file `.env`.
- Chỉ rõ **lấy khoá ở đâu**: link trang tạo khoá + các bước bấm (đọc tài liệu của dịch vụ). Ghi các bước đó vào `help_text` của `require_config`.
- Cách điền: "mở tool, dán khoá vào ô hiện ra, bấm **Lưu**".
- Người dùng tự dán khoá vào khung chat → ghi vào `config/.env` giúp họ (sửa đúng dòng `TEN_KEY=`), **không nhắc lại khoá** trong câu trả lời, không ghi vào file nào khác. Không chủ động xin người dùng gửi khoá qua chat.
- Nếu buộc phải viết theo API giả định (chưa có tài liệu), ghi rõ điều đó trong `project_overview.md`, `feature_log.md` và tin nhắn cuối — không báo "đã xong" như tool chạy được thật.

---

## 4. CẤU TRÚC CODE — ĐẶT FILE Ở ĐÂU

| Cần làm | Đặt ở | Ghi chú |
|---|---|---|
| Một màn hình của tool | `src/pages/<ten>.py` | Đăng ký trong `PAGES` ở `app.py`. Tool 1 màn hình thì sửa thẳng `src/pages/home.py` |
| Khối giao diện dùng lại nhiều lần | `src/components/<ten>.py` | |
| Gọi API, xử lý dữ liệu, tạo file | `src/services/<ten>_service.py` | Không dùng widget Streamlit ở đây |
| Dữ liệu cần nhớ trong phiên (kết quả, job id...) | `DEFAULTS` trong `src/utils/state_manager.py` | **Không** đưa key của widget vào DEFAULTS |
| Đọc cấu hình / API key | `get_config()` trong `config/settings.py` | Màn hình cần key: `require_config()` trong `src/utils/ui.py` |
| File tool sinh ra (video, ảnh, CSV) | `output_dir("ten_muc")` trong `config/settings.py` | Thư mục `outputs/` không lên Git |
| Dữ liệu mẫu / dữ liệu tĩnh | `data/` | |

- `app.py` chỉ cấu hình trang + danh sách `PAGES`. Không viết tính năng trong `app.py`.
- Mỗi file dưới ~150 dòng; dài hơn thì tách sang `components/` hoặc `services/`.

---

## 5. QUY TẮC KỸ THUẬT

**Giao diện** (chi tiết: `contexts/rules/coding_standards.md`)
- Chỉ dùng widget Streamlit có sẵn; không viết HTML/CSS/JS.
- Không dùng emoji màu. Dùng icon `:material/ten_icon:`.
- Đầu mỗi màn hình gọi `page_header(...)` trong `src/utils/ui.py`.
- Không dùng `use_container_width` (đã bỏ) — dùng `width="stretch"`.

**Session state**
- Đọc bằng `st.session_state.get("ten_key")`. Đặt tên key có tiền tố theo màn hình (vd `report_job_id`).
- Key của widget để Streamlit tự quản lý; cần giữ giá trị khi chuyển màn hình thì dùng `persist_state="session"`.

**Bảo mật** (chi tiết: `contexts/rules/security_rules.md`)
- Không viết API key/mật khẩu trong code; không in key ra màn hình hay log. Không tắt SSL (`verify=False`).
- `file_uploader` luôn giới hạn `type=[...]`.

**Dữ liệu cá nhân / nhạy cảm** (chi tiết: `security_rules.md` mục 5)
- Không gửi dữ liệu đó sang API bên ngoài (kể cả AI) khi người dùng chưa đồng ý rõ ràng; nên ẩn danh hoá trước (bỏ tên, SĐT, số giấy tờ...).
- Không in nội dung dữ liệu ra log; không lưu file người dùng tải lên trừ khi tính năng cần.
- Không đưa dữ liệu thật vào `data/` hay lên Git. Deploy lên Coolify → **bắt buộc** đặt mật khẩu cho tool.

**Đọc / xuất file Excel, CSV**
- Đọc bằng `pandas` (`openpyxl` đã có sẵn cho `.xlsx`); đặt hàm đọc trong service, bọc `@st.cache_data` khi file lớn.
- Kiểm tra cột cần thiết có trong file; thiếu thì báo rõ thiếu cột nào. Xuất CSV dùng `encoding="utf-8-sig"` để Excel hiện đúng tiếng Việt.

**Thu thập dữ liệu từ web** (chi tiết: `security_rules.md` mục 6)
- Ưu tiên API chính thức; có `timeout`, nghỉ giữa các lần gọi, giới hạn số trang. Không vượt đăng nhập / captcha, không thu thập thông tin cá nhân nếu không cần.

**Gọi API & xử lý lỗi**
- Dùng `requests`, luôn có `timeout`. Lỗi trong service → `raise`; màn hình bắt lỗi và hiện `st.error(...)` dễ hiểu.

**Tác vụ chạy lâu** (tạo video, xử lý hàng loạt — API trả job id rồi phải hỏi trạng thái)
- Bấm nút → gửi job **một lần** → lưu job id → `st.rerun()`. **Khoá nút gửi** (`disabled=True`) khi đang có job, tránh gửi trùng tốn tiền.
- Hỏi trạng thái bằng `@st.fragment(run_every="5s")`, có **thời gian chờ tối đa**; xong thì `st.rerun(scope="app")`.
- Lưu job id ra file trong `outputs/` (không chỉ session state) để F5 / đóng tab vẫn theo dõi tiếp được.
- Tải kết quả vào `output_dir(...)`; nút tải dùng `st.download_button(..., on_click="ignore")`.
- Upload file > 200MB: tăng `maxUploadSize` trong `.streamlit/config.toml`.

---

## 6. TOOL SẼ CHẠY TRÊN COOLIFY NỘI BỘ (DOCKER)

Tool được deploy bằng `Dockerfile` có sẵn (hướng dẫn cho người dùng: `DEPLOY-COOLIFY.md`). Viết code sao cho chạy được cả trên máy lẫn trong container:
- **Không** tạo Dockerfile / docker-compose / nixpacks khác; không đổi lệnh chạy và cổng trong `Dockerfile`.
- Cần phần mềm hệ thống (vd `ffmpeg`): thêm vào dòng `apt-get install` trong `Dockerfile` **và** cài trên máy theo `environment_setup.md`.
- File cần giữ lâu dài **chỉ** ghi vào `outputs/` qua `output_dir()` (trên Coolify thư mục này được gắn Persistent Storage). Ghi chỗ khác sẽ mất khi deploy lại.
- Nhiều người dùng chung 1 tool trên Coolify: đặt tên file kết quả theo job id / thời gian để không ghi đè nhau; không lưu dữ liệu người dùng vào biến toàn cục.
- Key mới: ngoài `config/.env.example`, nhắc người dùng thêm key đó vào **Environment Variables** trên Coolify.
- Người dùng muốn deploy: hướng dẫn theo `DEPLOY-COOLIFY.md`. Commit / push lên Git chỉ làm khi người dùng đồng ý.

---

## 7. TRƯỚC KHI BÀN GIAO (BẮT BUỘC)

1. Chạy `<python của .venv> scripts/check.py` và sửa đến khi đạt (sửa cả mục CẢNH BÁO nếu được). Script soát quy tắc + mở từng màn hình, không bấm nút — luồng chính (gọi service) cần tự chạy thử thêm.
2. Thêm 1 mục vào `contexts/features/feature_log.md`: ngày, tính năng, file đã sửa (đường dẫn tương đối), key session state mới, API key cần có.
3. Kết thúc câu trả lời bằng:
   - Tóm tắt 2–3 dòng đã làm gì.
   - Cách mở tool: **Windows** nháy đúp `run.bat`; **macOS** chạy `./run.sh`.
   - Nếu tool cần khoá: lấy khoá ở đâu (link + các bước), rồi "mở tool, dán khoá vào ô hiện ra, bấm **Lưu**".
