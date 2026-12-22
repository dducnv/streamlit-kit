**Tiếng Việt** | [English](README.en.md)

# Streamlit Kit — tự làm tool web bằng cách nói chuyện với AI

[![check](https://github.com/dducnv/streamlit-kit/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/dducnv/streamlit-kit/actions/workflows/check.yml)
[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.15](https://img.shields.io/badge/python-3.15-blue.svg)

Bạn **không cần biết lập trình**. Mở công cụ AI (Claude Code, Cursor, Codex...), mô tả bằng lời công việc bạn muốn tự động hoá, AI làm ra một **tool web chạy ngay trên máy bạn**: viết code, cài đặt, tự kiểm tra và sửa lỗi.

**Cách hoạt động:**
1. Dán một câu cho AI → AI tải khung về và hỏi bạn vài câu về tool.
2. AI xây tool, tự kiểm tra từng màn hình và kết quả tính toán.
3. Nháy đúp `run.bat` (Windows) hoặc chạy `./run.sh` (macOS) → tool mở trên trình duyệt.

**Ví dụ tool bạn có thể làm:**
- Gộp và tổng hợp hàng chục file Excel, xuất báo cáo theo mẫu.
- Tải file lên → kiểm tra dữ liệu thiếu / sai → tải file đã làm sạch về.
- Tra cứu, lọc, vẽ biểu đồ từ dữ liệu của phòng ban.
- Gọi dịch vụ AI để viết nội dung, tóm tắt tài liệu, phân loại phản hồi khách hàng.
- Thu thập dữ liệu từ trang web / API rồi xuất CSV.

**Khác gì tự viết Streamlit:**
- **Quy tắc sẵn cho AI** (`AGENTS.md` + skill): AI hỏi đúng câu, đặt code đúng chỗ, tra tài liệu trước khi gọi API, không bịa công thức.
- **Không cần cài Python trước**: lần đầu chạy tự cài mọi thứ, máy nào cũng ra cùng một bộ thư viện.
- **Tự kiểm tra trước khi bàn giao**: mở thử từng màn hình, soát lỗi hay gặp (thiếu timeout, lộ khoá...), chạy lại phép tính với dữ liệu mẫu.
- **Ô nhập khoá ngay trên tool**: dán API key vào ô, bấm Lưu — không phải sửa file cấu hình.
- **Mỗi lần xong tính năng đều lưu phiên bản**: hỏng thì nói "quay lại bản trước".
- **Tự nhận bản mới của khung**: quy tắc, script được cải tiến thì mọi tool tự cập nhật.
- **Tính năng AI đề xuất khi bạn nhắc tới** (hỏi trước, bạn đồng ý mới thêm):
  - **Người dùng thấy tool đã được kiểm tra**: thanh bên hiện "Đã kiểm tra kết quả: 5/5 đạt", mở ra xem từng phép thử với dữ liệu mẫu.
  - **Bác sĩ tool**: AI khám tool (thư viện cũ, model AI sắp bị ngừng, phép tính còn đúng không) và sửa trước khi hỏng.
  - **Chia sẻ cho cả phòng**: bật đăng nhập, mỗi người một tài khoản, quản trị viên xem nhật ký ai làm gì.
  - **AI trong tool có giới hạn chi phí**: hạn mức tiền mỗi ngày, ẩn danh dữ liệu trước khi gửi, hoặc dùng AI chạy ngay trên máy cho dữ liệu nhạy cảm.
  - **Xuất file theo mẫu Word của bạn**: hợp đồng, phiếu lương, công văn — xuất hàng loạt.
  - **Tự gửi và tự chạy theo giờ**: gửi kết quả qua email / Telegram, "8h sáng tự làm báo cáo".
- AI trả lời và làm giao diện **bằng ngôn ngữ của bạn**. Muốn cho cả nhóm dùng: có sẵn `Dockerfile` để đưa lên máy chủ.

**Bắt đầu nhanh** — mở công cụ AI ở thư mục chứa các dự án (Windows nên dùng `C:\Projects`), dán:
> *"Tạo tool mới từ https://github.com/dducnv/streamlit-kit. Hỏi tôi tên tool trước, tải về thư mục mang tên đó rồi làm theo AGENTS.md bên trong."*

> **Mới bắt đầu?** Xem [hướng dẫn từng bước có hình](https://dducnv.github.io/streamlit-kit/huong-dan.html), [ví dụ tool theo nghề](https://dducnv.github.io/streamlit-kit/) hoặc [SETUP-GUIDE.md](SETUP-GUIDE.md) (4 bước).

**Mỗi tool = một bản sao (clone) riêng của khung này.**

---

## 1. TẠO TOOL MỚI TỪ KHUNG NÀY

**Cách 1 — nhờ AI (dễ nhất).** Mở công cụ AI (Claude Code, Cursor...) ở thư mục chứa các dự án (Windows nên dùng `C:\Projects`), dán:
> *"Tạo tool mới từ https://github.com/dducnv/streamlit-kit. Hỏi tôi tên tool trước, tải về thư mục mang tên đó rồi làm theo AGENTS.md bên trong."*

AI hỏi tên tool, tải khung về đúng thư mục, tự tách khỏi repo khung và cài môi trường. Lần sau mở công cụ AI **ngay trong thư mục tool**.

**Tên thư mục:** chữ thường, không dấu, không khoảng trắng, nối bằng `-` — vd "Tool Báo Cáo" → `tool-bao-cao`. Tên có dấu hiển thị trên tool do AI đặt riêng.

**Cách 2 — tự gõ lệnh.** Thay `ten-du-an` bằng tên thư mục của tool. Lệnh dưới đây tải khung về **thư mục mới mang tên đó**. Lần đầu bạn nhờ AI làm tool, AI tự tách tool khỏi repo khung (không đẩy nhầm lên đó) và **tự cập nhật khi khung có bản mới**.

**Windows — PowerShell** (bấm phím Windows, gõ `PowerShell`, Enter):
```powershell
mkdir C:\Projects -Force; cd C:\Projects
git clone https://github.com/dducnv/streamlit-kit.git ten-du-an
```

**Windows — cmd (Command Prompt):**
```bat
mkdir C:\Projects 2>nul & cd /d C:\Projects
git clone https://github.com/dducnv/streamlit-kit.git ten-du-an
```

**macOS / Linux:**
```bash
git clone https://github.com/dducnv/streamlit-kit.git ten-du-an
```

**Cách 3 — một dòng lệnh, không cần Git.** Dán vào cửa sổ lệnh, lệnh hỏi tên tool rồi tải khung về `C:\Projects\<tên>` (macOS / Linux: `~/Projects/<tên>`) và hỏi có mở tool luôn không. Máy có Git thì tải bằng Git (tool tự nhận cập nhật khung); không có thì tải bản nén.

**Windows — PowerShell:**
```powershell
irm https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.ps1 | iex
```

**macOS / Linux — Terminal:**
```bash
curl -fsSL https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.sh | bash
```

**Cách 4 — đang dùng Claude Code: cài plugin, rồi cứ nói "làm cho tôi cái tool...".** AI tự giới thiệu khung, hỏi tên tool, bạn đồng ý thì AI tự cài. Gõ trong Claude Code:
```
/plugin install streamlit-kit --marketplace dducnv/streamlit-kit
```
Bản Claude Code cũ: `/plugin marketplace add dducnv/streamlit-kit` rồi `/plugin install streamlit-kit@streamlit-kit`. Công cụ AI khác: chép thư mục `plugins/streamlit-kit/skills/build-tool/` vào thư mục skill của công cụ đó.

Ghi chú:
- Muốn lưu tool lên GitHub riêng: tạo repo trống rồi nhờ AI *"đưa tool lên repo <link> giúp tôi"*.
- Máy chưa có Git? Dùng **Cách 3**, hoặc trên GitHub bấm **Code → Download ZIP**, giải nén và đổi tên thư mục thành `ten-du-an`. Không có Git thì tool chưa tự lưu phiên bản / nhận cập nhật khung — cài Git sau rồi nhờ AI *"liên kết tool với khung gốc"*.
- **Windows:** đặt thư mục ở đường dẫn ngắn, **không nằm trong OneDrive** (như `C:\Projects\ten-du-an\` ở trên). Desktop và Documents thường bị OneDrive đồng bộ, dễ làm lỗi cài đặt.

## 2. CHẠY TOOL (1-CLICK)

| Máy | Cách chạy |
|---|---|
| **Windows** | Nháy đúp **`run.bat`** |
| **macOS / Linux** | Mở Terminal tại thư mục, gõ `./run.sh` |

Lần đầu mất vài phút để cài đặt; các lần sau mở gần như ngay. Script tự động:
- Tải công cụ cài đặt **uv** (vào thư mục người dùng, không cần quyền admin) — uv tự tải đúng bản Python cho tool, **không cần cài Python trước**.
- Tạo môi trường riêng `.venv` và cài đúng các phiên bản thư viện đã khoá (máy nào cũng giống nhau).
- Mạng công ty chặn tải uv? Script tự dùng Python có sẵn trên máy (chưa có thì hỏi bạn có muốn cài Python 3.12 tự động không).
- Tạo file cấu hình `config/.env` và mở tool trên trình duyệt.

Gặp lỗi? Copy thông báo lỗi trong cửa sổ đen gửi cho AI kèm câu:
> *"Đọc contexts/rules/environment_setup.md và sửa lỗi này giúp tôi."*

## 3. XÂY TOOL BẰNG AI

Mở thư mục tool bằng công cụ AI của bạn rồi mô tả tool muốn làm. AI tự đọc quy tắc trong `AGENTS.md`.

**Mẫu prompt khởi tạo:**
> *"Tôi muốn làm tool: tôi tải lên file Excel, tool tính tổng theo từng nhóm, vẽ biểu đồ và cho tôi tải file kết quả về."*

**Chưa biết làm tool gì?**
> *"Tôi chưa có ý tưởng. Hỏi tôi vài câu về công việc rồi gợi ý tool giúp tôi."*

**Mẫu prompt chỉnh sửa:**
> *"Thêm nút xuất file Excel và bộ lọc theo khoảng ngày ở thanh bên."*

**Mẫu prompt sửa lỗi:**
> *"Bấm nút Xử lý thì báo lỗi, kiểm tra và sửa giúp tôi."*

**Quay lại bản cũ** (mỗi lần AI làm xong một tính năng đều tự lưu một phiên bản):
> *"Tool đang lỗi sau lần sửa vừa rồi, quay lại bản trước giúp tôi."*  
> *"Cho tôi xem các bản đã lưu, tôi muốn quay lại bản hôm qua."*

## 4. KHOÁ TRUY CẬP (API KEY), DỮ LIỆU & BẢO MẬT

- Tool cần khoá truy cập (API key) thì tự hiện ô **"Cần khoá truy cập"**: dán khoá vào, bấm **Lưu** là xong. Không cần mở file nào. AI sẽ chỉ bạn lấy khoá ở đâu.
- Khoá được lưu trong `config/.env` trên máy bạn, **không** được đưa lên Git. Đừng gửi file đó cho ai.
- Tool xử lý **dữ liệu cá nhân / nhạy cảm** (họ tên, số điện thoại, địa chỉ...): nói rõ với AI ngay từ đầu để AI không gửi dữ liệu ra ngoài khi bạn chưa đồng ý.
- Nếu đưa tool lên một link chung cho nhiều người dùng: phải có đăng nhập/mật khẩu, nếu không ai có link cũng dùng được khoá (và tiêu tiền) của bạn hoặc xem được dữ liệu. Xem `contexts/rules/security_rules.md`.
- *(Tuỳ chọn)* Muốn đưa tool lên mạng cho nhiều người cùng dùng: nhờ AI hướng dẫn từng bước.

---

## CẤU TRÚC THƯ MỤC

```
tool-cua-ban/
├── run.bat / run.sh        # Nháy đúp để chạy trên máy
├── Dockerfile              # Dùng khi đưa tool lên máy chủ (tuỳ chọn, không cần sửa)
├── AGENTS.md / CLAUDE.md   # Quy tắc cho AI
├── app.py                  # Khai báo các màn hình (PAGES)
├── config/                 # settings.py, .env.example, .env (key thật, không lên Git)
├── src/
│   ├── pages/              # Mỗi file = 1 màn hình của tool
│   ├── components/         # Khối giao diện dùng lại
│   ├── services/           # Gọi API, xử lý dữ liệu
│   └── utils/              # Session state, khối UI chung
├── scripts/                # bootstrap.py (chuẩn bị máy), check.py (AI tự kiểm tra), update_base.py (cập nhật khung)
├── contexts/               # Bộ nhớ cho AI: quy tắc + nhật ký tính năng
├── data/                   # Dữ liệu tĩnh / mẫu
└── outputs/                # File tool sinh ra (video, ảnh, CSV) — không lên Git
```

Chi tiết cho AI: `contexts/rules/architecture_map.md`.

## DÀNH CHO NGƯỜI BẢO TRÌ KHUNG

- Thư viện và Python do **uv** quản lý: `pyproject.toml` (khoảng phiên bản), `uv.lock` (bản đã khoá), `.python-version` (bản Python — hiện là 3.15). `requirements.txt` tự sinh từ `uv.lock` (cho Docker và cách cài dự phòng bằng pip). Streamlit ≥ 1.60 (bản có sẵn skill `developing-with-streamlit` cho AI).
- **Cập nhật thư viện:** Dependabot (`.github/dependabot.yml`) mỗi tuần mở PR — bản nhỏ / bản vá gộp 1 PR, bản lớn mỗi thư viện 1 PR. PR chạy qua GitHub Actions; gộp vào `main` → bước phát hành tự tạo lại `requirements.txt` rồi đưa lên `stable`. Tool tự xoá `dependabot.yml` khi tách khỏi khung (không bị PR lạ).
- **Nâng bản Python:** sửa `.python-version` và dòng `FROM python:X.Y-slim` trong `Dockerfile` (check.py báo lỗi nếu lệch), `uv lock`, chạy thử rồi đẩy lên `main`; tool nhận qua cập nhật khung và `uv sync` tự tạo lại `.venv`.
- `scripts/bootstrap.py` chép skill `developing-with-streamlit` (đi kèm thư viện Streamlit) vào `.claude/skills/` và `.agents/skills/` (chép thật, không symlink để chạy được trên Windows).
- Skill riêng của khung đặt ở `.agents/skills/<ten>/SKILL.md` (lên Git): `researching-before-building` (tra tài liệu API, xác nhận công thức chuyên môn), `verifying-tool-results` (chạy luồng chính với dữ liệu mẫu), `updating-from-base` (tách repo khung, gộp bản mới). Bản chép ở `.claude/skills/` cũng lên Git để clone về mở Claude Code là có skill ngay; `bootstrap.py` tự chép đè từ `.agents/skills/` nên **chỉ sửa skill ở `.agents/skills/`**. Công cụ AI khác đọc theo đường dẫn ghi trong `AGENTS.md`.
- `scripts/check.py` kiểm tra cú pháp, soát quy tắc (SSL, key viết thẳng, độ dài file...) và chạy thử mọi màn hình bằng `streamlit.testing` — chạy trước khi phát hành khung.
- Deploy (tuỳ chọn) bằng Coolify + `Dockerfile`: hướng dẫn cho AI ở `contexts/rules/deploy_coolify.md`. `Dockerfile` đặt `APP_DEPLOYED=true` để `require_config()` biết đang chạy trên máy chủ (không hiện ô nhập khoá).
- Cập nhật khung: tool giữ remote `base` → `scripts/update_base.py` + skill `updating-from-base` tự gộp bản mới. Mỗi thay đổi khung ghi vào **`contexts/base_changelog.md`** (không ghi vào `feature_log.md`, để tool không bị xung đột khi cập nhật).
- **Phát hành:** cứ đẩy lên `main`. GitHub Actions (`.github/workflows/check.yml`) chạy `check.py`; **đạt** thì tự đưa sang nhánh `stable` → các tool nhận ở phiên AI kế tiếp; **không đạt** thì dừng, tool không bị ảnh hưởng. `stable` là nhánh mặc định trên GitHub nên người mới clone cũng nhận bản đã kiểm tra.
- Đổi địa chỉ repo khung (fork): sửa `BASE_URL` trong `scripts/update_base.py` (hoặc biến môi trường `BASE_REPO_URL`).
- `.gitattributes` giữ CRLF cho `run.bat` (thiếu CRLF thì `.bat` chạy sai).
- `.claude/settings.json` (lên Git): quyền cho Claude Code — cho sẵn các lệnh an toàn của khung (chạy `scripts/*.py` bằng Python của `.venv`, `uv sync` / `add` / `remove` / `lock`, git đọc / add / commit), **hỏi** trước `git push` / `git reset --hard` / `rm -rf`, **chặn** đọc `config/.env` và file đăng nhập. Tool muốn thêm quyền riêng → `.claude/settings.local.json` (không lên Git) để không xung đột khi cập nhật khung.

## ĐÓNG GÓP

Báo lỗi, góp ý, khoe tool bạn làm hay gửi Pull Request đều được chào đón — kể cả khi bạn không biết code. Xem [CONTRIBUTING.md](CONTRIBUTING.md) và [Discussions](https://github.com/dducnv/streamlit-kit/discussions).
