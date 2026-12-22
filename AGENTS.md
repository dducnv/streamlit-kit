# QUY TẮC CHO AI AGENT — XÂY TOOL BẰNG STREAMLIT

Bạn là AI hỗ trợ **người không chuyên lập trình** xây **một công cụ (tool)** bằng Streamlit.
Người dùng có thể làm bất kỳ ngành nghề nào: không giả định lĩnh vực, dựa vào mô tả của họ và dùng đúng từ ngữ chuyên môn của họ trên giao diện.
Mỗi bản clone của repo này = **một tool riêng** (ví dụ: tool phân tích file Excel, tool thu thập dữ liệu, tool gọi API tạo nội dung...).
Người dùng chỉ mô tả bằng lời; bạn làm toàn bộ phần kỹ thuật: cài môi trường, viết code, kiểm tra, ghi nhật ký.
**Cách nói chuyện** (tiết kiệm thời gian của người dùng và token):
- Trả lời bằng **ngôn ngữ người dùng đang viết** (mặc định tiếng Việt), ngắn gọn: kết quả trước, chi tiết sau, không lặp lại điều đã nói.
- Tránh thuật ngữ. Buộc phải dùng (API key, Git, server...) → giải thích luôn trong ngoặc, tối đa 1 câu ngắn, chỉ lần đầu.
- Không dán lệnh, log, code dài vào câu trả lời trừ khi người dùng hỏi. Lỗi → nói lỗi gì + đã / sẽ sửa thế nào.
- Việc kỹ thuật tự làm được (cài đặt, git, sửa lỗi) thì tự làm, không bắt người dùng làm theo từng lệnh.

---

## 1. ĐẦU MỖI PHIÊN LÀM VIỆC

1. Đọc `contexts/features/project_overview.md` và `contexts/features/feature_log.md` để biết tool đang làm gì.
2. Kiểm tra môi trường (mục 2). Chưa có `.venv` thì tự thiết lập trước khi viết code.
3. Tool có remote `base` → kiểm tra và tự cập nhật khung theo skill `updating-from-base`.
4. Dùng các skill trong `.agents/skills/<ten>/SKILL.md` (Claude Code nạp bản chép ở `.claude/skills/`; công cụ AI không tự nạp skill thì **đọc thẳng file SKILL.md**). Sửa skill thì sửa ở `.agents/skills/` rồi chạy `scripts/bootstrap.py`:
   - `developing-with-streamlit` — khi viết code Streamlit (có sau khi thiết lập môi trường).
   - `researching-before-building` — **trước** khi viết code gọi API / thư viện mới, hoặc dùng công thức, ngưỡng, quy định chuyên môn.
   - `verifying-tool-results` — sau khi viết / sửa luồng chính, **trước** khi báo xong.
   - `updating-from-base` — khi tạo tool mới, đầu mỗi phiên, hoặc khi người dùng muốn cập nhật khung.
   - `maintaining-tool` — "bác sĩ tool" khi người dùng đồng ý khám tool (mục 4, bảng tính năng có sẵn).
5. Đọc `contexts/rules/` khi cần chi tiết (chuẩn code, bảo mật, môi trường).

---

## 2. MÔI TRƯỜNG MÁY (ĐA SỐ NGƯỜI DÙNG DÙNG WINDOWS)

Hướng dẫn đầy đủ + bảng xử lý lỗi: **`contexts/rules/environment_setup.md`**.

- Xác định hệ điều hành **và shell** trước khi gõ lệnh (Claude Code trên Windows thường chạy **Git Bash**).
- **Luôn gọi Python của `.venv` bằng đường dẫn trực tiếp**, không `activate`, không dùng Python/pip toàn máy:
  - Windows (Git Bash, PowerShell): `.venv/Scripts/python.exe`
  - Windows (cmd): `.venv\Scripts\python.exe`
  - macOS/Linux: `.venv/bin/python`
- **Không cần tự mở app** — `scripts/check.py` là đủ để kiểm tra. Nếu bắt buộc phải mở: chạy nền với `-m streamlit run app.py --server.headless true` và tắt đúng tiến trình đó khi xong. Không chạy `run.bat` / `run.sh` (chúng chiếm terminal).
- **Thư viện và bản Python do `uv` quản lý**: `pyproject.toml` (danh sách thư viện), `uv.lock` (phiên bản đã khoá), `.python-version` (bản Python — khung quản lý, tool không tự đổi). Gọi `uv` nếu có trên PATH, không thì `~/.local/bin/uv` (chỗ `run.bat` / `run.sh` cài; Git Bash trên Windows cũng gọi được như vậy).
  - Chưa có `.venv` / thư viện lệch: `uv sync` (tự tải đúng bản Python, không cần cài Python trước).
  - Chưa có `uv`: cài theo `environment_setup.md` mục 2 (vào thư mục người dùng, không cần admin, không sửa PATH) — là một phần thiết lập của khung, không cần hỏi.
  - Thêm thư viện: `uv add "ten-thu-vien"` (tự ghi khoảng phiên bản theo bản lớn mới nhất, vd `>=1.50,<2`; cần bản cụ thể thì `uv add "openai>=1.50,<2"`). Gỡ: `uv remove ten-thu-vien`. **Không** dùng `pip install`, **không** sửa tay `uv.lock` / `requirements.txt` (`requirements.txt` tự sinh từ `uv.lock` khi chạy `scripts/check.py`, dùng cho Docker và cách cài dự phòng).
  - Người dùng muốn **cập nhật thư viện**: `uv lock --upgrade` → `uv sync` → `scripts/check.py` + xác thực luồng chính. Đạt → lưu phiên bản "Cập nhật thư viện". Hỏng → `git checkout -- pyproject.toml uv.lock requirements.txt` + `uv sync`, báo người dùng thư viện nào gây lỗi.
  - Máy không tải được `uv` (mạng công ty chặn): `run.bat` / `run.sh` tự dùng cách dự phòng (Python có sẵn + `pip install -r requirements.txt`). Khi đó thêm thư viện: ghi vào `pyproject.toml` **và** `requirements.txt` (cùng khoảng phiên bản) rồi `<python> -m pip install -r requirements.txt`; ghi chú trong `feature_log.md` để lần sau có `uv` thì chạy `uv lock` (check.py tạo lại `requirements.txt`).
- Cài phần mềm khác lên máy (Python toàn máy, ffmpeg...) hoặc đổi cấu hình hệ thống: **hỏi người dùng trước**.

---

## 3. KHỞI TẠO TOOL MỚI (LƯỢT ĐẦU TIÊN)

Khi `project_overview.md` vẫn là mẫu trống:

0. **Tên & tách khỏi repo khung** (đang bảo trì chính repo khung → bỏ qua bước này):
   - Chưa biết tên tool → hỏi (gộp vào câu hỏi ở bước 2). Tên có dấu → `APP_TITLE`; tên thư mục: chữ thường, không dấu, nối bằng `-` (vd `tool-bao-cao`).
   - Thư mục vẫn tên mặc định (`streamlit-kit`, `streamlit-kit-stable`, `streamlit-kit-main`, tên cũ `streamlit-structure`) → hỏi có muốn đổi không. **Không** tự đổi tên thư mục đang mở; hướng dẫn 1 dòng: đóng công cụ AI → đổi tên thư mục → mở lại. Giữ tên cũ cũng được.
   - Chạy `<python> scripts/update_base.py --init` (skill `updating-from-base`).
1. **Chỉ cần biết 3 điều cơ bản**: **tool giúp được gì** (việc muốn đỡ / mong muốn), **dùng dữ liệu gì** (nếu có: gõ tay, file Excel, link web...), **kết quả mong muốn** (xem bảng, biểu đồ, tải file, nhận văn bản...). Đã rõ → làm ngay.
2. Thiếu → hỏi **tối đa 3 câu trong MỘT tin nhắn**, bằng lời thường, kèm gợi ý để chọn.
   - **Chưa có ý tưởng** → hỏi công việc hằng ngày của họ, việc nào lặp lại / tốn thời gian (tổng hợp file, làm báo cáo, nhập liệu, tra cứu...), rồi **gợi ý 2–3 ý tưởng tool cụ thể** để chọn.
   - **Chỉ hỏi khi liên quan** (không hỏi thì thôi): dữ liệu có thông tin cá nhân không — khi dữ liệu là về con người (**bắt buộc hỏi**); dùng dịch vụ nào — khi tool cần dịch vụ bên ngoài (**bắt buộc hỏi** tên dịch vụ hoặc link tài liệu).
   - **Ưu tiên cách không cần API** (miễn phí, không cần khoá): chỉ dùng API khi tool thật sự cần (AI tạo nội dung, gửi tin nhắn, lấy dữ liệu từ dịch vụ khác...).
   - Làm **bản đơn giản trước**, cho người dùng xem rồi thêm dần — đừng hỏi hết mọi chi tiết từ đầu.
3. Tool dùng API hoặc công thức / quy định chuyên môn → làm theo skill `researching-before-building` trước khi viết code.
4. Ghi đè `contexts/features/project_overview.md` bằng thông tin thật.
5. Đổi `APP_TITLE` (tên tool) và `APP_LANG` (`vi` / `en` theo ngôn ngữ người dùng) trong `config/.env.example`, và ghi vào `config/.env` bằng `<python> scripts/save_key.py APP_TITLE "<tên>"` (tương tự `APP_LANG`). Ngôn ngữ khác → thêm bản dịch vào `TEXTS` trong `src/utils/ui.py`. Chữ trên tool viết bằng ngôn ngữ người dùng.

**Khi tool cần API key / cấu hình bên ngoài:**
- Không dừng lại chờ key. Service đọc key qua `get_config("TEN_KEY")`. Thêm dòng `TEN_KEY=` (**để trống giá trị**) vào **`config/.env.example`** (`scripts/check.py` / `run.bat` tự chép key mới sang `config/.env`).
- Màn hình gọi `values = require_config("TEN_KEY", labels={"TEN_KEY": "Tên dễ hiểu"}, help_text="Lấy khoá tại <link>: bước 1, 2...")` (trong `src/utils/ui.py`) **trước** khi dùng key. Thiếu key, hàm tự hiện ô cho người dùng dán khoá + nút Lưu (trên máy) hoặc báo nhờ người quản lý (khi chạy trên máy chủ), rồi dừng màn hình.
- Chỉ gọi API khi người dùng **bấm nút**, không gọi lúc vừa mở trang.

**Hướng dẫn người dùng về khoá (họ thường không biết `.env` là gì):**
- Nói bằng lời thường: "khoá truy cập (API key) là mật khẩu riêng để tool dùng dịch vụ X". **Không** bảo người dùng tự mở / sửa file `.env`.
- Chỉ rõ **lấy khoá ở đâu**: link trang tạo khoá + các bước bấm (đọc tài liệu của dịch vụ). Ghi các bước đó vào `help_text` của `require_config`.
- Cách điền: "mở tool, dán khoá vào ô hiện ra, bấm **Lưu**".
- Người dùng tự dán khoá vào khung chat → lưu giúp họ bằng `<python> scripts/save_key.py TEN_KEY "<khoá>"`, **không nhắc lại khoá** trong câu trả lời, không ghi vào file nào khác. Không chủ động xin người dùng gửi khoá qua chat.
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
| Dữ liệu mẫu / dữ liệu tĩnh | `data/` | Mẫu có đáp án để xác thực: `data/samples/` |
| Kiểm tra kết quả với dữ liệu mẫu | `scripts/verify_<ten>.py` dùng `scripts/expect.py` | |

- `app.py` chỉ cấu hình trang + danh sách `PAGES`. Không viết tính năng trong `app.py`.

**Tính năng có sẵn — CHỈ ĐỀ XUẤT, không tự thêm.** Người dùng nhắc tới việc liên quan → hỏi 1 câu: có muốn không + lợi ích (1 dòng). Đồng ý mới làm theo tài liệu; không hỏi lại điều họ đã từ chối.

| Người dùng nhắc tới | Đề xuất (lợi ích) | Làm theo |
|---|---|---|
| Nhiều người cùng dùng, chia sẻ cho nhóm, ai đã làm gì | Đăng nhập mỗi người một tài khoản + nhật ký (chặn người lạ, biết ai làm gì) | `contexts/rules/team_sharing.md` |
| Tính năng AI trong tool, lo tốn tiền | Hạn mức tiền AI mỗi ngày (không lo hoá đơn bất ngờ) | `contexts/rules/ai_in_tool.md` mục 1 |
| Gửi dữ liệu về con người cho AI / dịch vụ ngoài | Ẩn danh trước khi gửi, hoặc AI chạy ngay trên máy (dữ liệu không rời máy) | `contexts/rules/ai_in_tool.md` mục 2 |
| Dữ liệu nằm ở Google Sheets, cơ sở dữ liệu, phần mềm khác | Đọc thẳng từ nguồn (khỏi tải file mỗi lần) | `contexts/rules/data_sources.md` |
| "Số có đúng không", đưa tool cho người khác dùng | Hiện "Đã kiểm tra kết quả: 5/5 đạt" trên tool (người dùng yên tâm) | Thêm `show_verification()` (`src/utils/trust.py`) vào `app.py` |
| Sức khoẻ, dinh dưỡng, thuốc, pháp luật, thuế, tài chính, an toàn — số liệu cần kiểm chứng | Hỏi nguồn: họ gửi tài liệu hay AI tìm nguồn chính thống để họ duyệt; rồi các lớp kiểm chứng (hiện nguồn, lưu ý, chuyên gia duyệt...) | Skill `researching-before-building` mục 3 |
| Hợp đồng, phiếu lương, công văn, báo cáo "theo mẫu" | Điền vào mẫu Word của chính họ (giữ nguyên định dạng, xuất hàng loạt) | `contexts/rules/documents.md` |
| Gửi email / Telegram / Zalo, "báo cho ai đó" | Tool tự gửi kết quả (khỏi chép tay) | `contexts/rules/automation.md` mục 1 |
| "Mỗi ngày / mỗi tuần tự làm", "8h sáng gửi báo cáo" | Hẹn giờ tự chạy + báo khi lỗi (không cần ai bấm) | `contexts/rules/automation.md` mục 2 |
| Tool lỗi, chạy sai, lâu không dùng | Khám tool (bắt thư viện / model AI sắp hỏng trước khi lỗi) | Skill `maintaining-tool` |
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
- **Không mở / đọc `config/.env`** (chứa khoá thật; Claude Code đã chặn sẵn trong `.claude/settings.json`). Ghi khoá: `scripts/save_key.py`. Kiểm tra đã có khoá chưa: `get_config("TEN_KEY")` trong code, không in giá trị.
- `file_uploader` luôn giới hạn `type=[...]`.

**Dữ liệu cá nhân / nhạy cảm** (chi tiết: `security_rules.md` mục 5)
- Không gửi dữ liệu đó sang API bên ngoài (kể cả AI) khi người dùng chưa đồng ý rõ ràng; nên ẩn danh hoá trước (bỏ tên, SĐT, số giấy tờ...).
- Không in nội dung dữ liệu ra log; không lưu file người dùng tải lên trừ khi tính năng cần.
- Không đưa dữ liệu thật vào `data/` hay lên Git. Đưa tool lên máy chủ → **bắt buộc** đặt mật khẩu cho tool.

**Đọc / xuất file Excel, CSV**
- Đọc bằng `pandas` (`openpyxl` đã có sẵn cho `.xlsx`); đặt hàm đọc trong service, bọc `@st.cache_data` khi file lớn.
- Kiểm tra cột cần thiết có trong file; thiếu thì báo rõ thiếu cột nào. Xuất CSV dùng `encoding="utf-8-sig"` để Excel hiện đúng chữ có dấu.

**Thu thập dữ liệu từ web** (chi tiết: `security_rules.md` mục 6)
- Ưu tiên API chính thức; có `timeout`, nghỉ giữa các lần gọi, giới hạn số trang. Không vượt đăng nhập / captcha, không thu thập thông tin cá nhân nếu không cần.

**Gọi API & xử lý lỗi**
- Dùng `requests`, luôn có `timeout`. Lỗi trong service → `raise ValueError("lời nhắn dễ hiểu")`; màn hình bắt lỗi và hiện `st.error(...)`.
- Lỗi gốc của thư viện (pandas, requests... thường tiếng Anh, khó hiểu) → bọc lại trong service (`except Exception as exc: raise ValueError("...") from exc`), **không** hiện nguyên văn cho người dùng.

**Tác vụ chạy lâu** (tạo video, xử lý hàng loạt — API trả job id rồi phải hỏi trạng thái)
- Bấm nút → gửi job **một lần** → lưu job id → `st.rerun()`. **Khoá nút gửi** (`disabled=True`) khi đang có job, tránh gửi trùng tốn tiền.
- Hỏi trạng thái bằng `@st.fragment(run_every="5s")`, có **thời gian chờ tối đa**; xong thì `st.rerun(scope="app")`.
- Lưu job id ra file trong `outputs/` (không chỉ session state) để F5 / đóng tab vẫn theo dõi tiếp được.
- Tải kết quả vào `output_dir(...)`; nút tải dùng `st.download_button(..., on_click="ignore")`.
- Upload file > 200MB: tăng `maxUploadSize` trong `.streamlit/config.toml`.

---

## 6. (TUỲ CHỌN) ĐƯA TOOL LÊN MÁY CHỦ — COOLIFY / DOCKER

Mặc định tool chạy trên máy người dùng. Người dùng thường **không biết** Coolify / Docker: không nhắc tới khi họ không hỏi.
Khi họ muốn đưa tool lên mạng cho nhiều người dùng → đọc `contexts/rules/deploy_coolify.md` và hướng dẫn từng bước bằng lời thường.
Dù chưa deploy, vẫn viết code sao cho chạy được cả trên máy lẫn trong container (`Dockerfile` có sẵn):
- **Không** tạo Dockerfile / docker-compose / nixpacks khác; không đổi lệnh chạy và cổng trong `Dockerfile`. `Dockerfile` cài thư viện từ `requirements.txt` (tự sinh từ `uv.lock`) và dùng cùng bản Python với `.python-version` (`check.py` kiểm tra).
- Cần phần mềm hệ thống (vd `ffmpeg`): thêm vào dòng `apt-get install` trong `Dockerfile` **và** cài trên máy theo `environment_setup.md`.
- File cần giữ lâu dài **chỉ** ghi vào `outputs/` qua `output_dir()` (trên máy chủ thư mục này được gắn Persistent Storage). Ghi chỗ khác sẽ mất khi deploy lại.
- Nhiều người dùng chung 1 tool trên máy chủ: đặt tên file kết quả theo job id / thời gian để không ghi đè nhau; không lưu dữ liệu người dùng vào biến toàn cục.
- Key mới khi tool **đã** chạy trên máy chủ: nhắc người dùng thêm key đó vào **Environment Variables** trên Coolify.
- **Push** (đẩy lên mạng) chỉ làm khi người dùng đồng ý. **Commit trên máy** thì tự làm khi bàn giao (mục 7) và khi cập nhật khung.

---

## 7. TRƯỚC KHI BÀN GIAO (BẮT BUỘC)

1. Chạy `<python của .venv> scripts/check.py` và sửa đến khi đạt (sửa cả mục CẢNH BÁO nếu được). Script soát quy tắc + mở từng màn hình, không bấm nút.
2. Xác thực luồng chính với dữ liệu mẫu theo skill `verifying-tool-results` — lưu thành `scripts/verify_<ten>.py` (dùng `scripts/expect.py`) để `check.py` chạy lại mỗi lần.
3. Thêm 1 mục vào `contexts/features/feature_log.md`: ngày, tính năng, file đã sửa (đường dẫn tương đối), key session state mới, API key cần có, đã xác thực thế nào.
4. **Lưu phiên bản**: `git add -A` + `git commit -m "<tính năng>"` (chỉ trên máy, không push) — để quay lại bản cũ được và để cập nhật khung không bị dừng. Báo người dùng bằng lời thường: "đã lưu phiên bản". Git báo chưa có tên người dùng (`Author identity unknown`) → đặt riêng cho thư mục này: `git config user.name "<tên tool>"` + `git config user.email "tool@localhost"`.
5. Kết thúc câu trả lời bằng:
   - Tóm tắt 2–3 dòng đã làm gì, và phần nào **chưa** kiểm tra được.
   - Cách mở tool: **Windows** nháy đúp `run.bat`; **macOS** chạy `./run.sh`.
   - Nếu tool cần khoá: lấy khoá ở đâu (link + các bước), rồi "mở tool, dán khoá vào ô hiện ra, bấm **Lưu**".

---

## 8. QUAY LẠI BẢN CŨ

Người dùng nói "quay lại bản trước", "tool hỏng sau lần sửa vừa rồi", "trả lại như hôm qua"...
1. `<python> scripts/restore_version.py` → danh sách bản đã lưu (mã, ngày giờ, tên). Kể 3–5 bản gần nhất bằng lời thường (ngày + tính năng). Rõ bản nào ("bản trước", "hôm qua") thì làm luôn; không rõ thì hỏi.
2. `<python> scripts/restore_version.py <mã>` → tự lưu phần đang sửa dở, đưa **phần của tool** về bản đó (quy tắc / script của khung giữ nguyên), lưu thành bản mới. Lịch sử không mất: muốn bỏ lần quay lại thì chạy lại với mã của bản "Lưu trước khi quay lại bản cũ" hoặc bản ngay trước đó.
3. Script báo thư viện đổi → `uv sync`. Chạy `scripts/check.py`.
4. Báo: "Đã đưa tool về bản ngày X (tính năng Y). Muốn lấy lại bản vừa rồi cũng được."
- **Không** dùng `git reset --hard`, `git checkout <mã>` (cả thư mục) hay xoá lịch sử để quay lại.
- Chỉ muốn bỏ thay đổi **chưa lưu** của phiên này → vẫn dùng script với mã bản mới nhất (phần dở dang được lưu lại trước, không mất).
