# STREAMLIT STARTER KIT — KHUNG TẠO TOOL CHO MARKETER

Khung dự án để **Marketer / Content Creator không biết code** tự xây công cụ web (tool tạo video, viết caption, báo cáo...) bằng cách **nói chuyện với AI** (Claude Code, Cursor, Codex, Antigravity...). AI viết code, cài môi trường và sửa lỗi; bạn chỉ mô tả ý tưởng.

**Mỗi tool = một bản sao (clone) riêng của khung này.**

> **Mới bắt đầu? Đọc [SETUP-GUIDE.md](SETUP-GUIDE.md)** — 4 bước, 5 phút.

---

## 1. TẠO TOOL MỚI TỪ KHUNG NÀY

Thay `ten-du-an` bằng tên tool của bạn (viết liền, không dấu, ví dụ `tool-tao-video`).
Các lệnh dưới đây tải khung về **thư mục mới mang tên đó**, rồi **cắt liên kết với repo gốc**: tool của bạn có lịch sử Git riêng, không đẩy nhầm lên repo khung.

**Windows — PowerShell** (bấm phím Windows, gõ `PowerShell`, Enter):
```powershell
mkdir C:\Projects -Force; cd C:\Projects
git clone --depth 1 https://github.com/dducnv/streamlit-structure.git ten-du-an
cd ten-du-an
Remove-Item -Recurse -Force .git
git init
```

**Windows — cmd (Command Prompt):**
```bat
mkdir C:\Projects 2>nul & cd /d C:\Projects
git clone --depth 1 https://github.com/dducnv/streamlit-structure.git ten-du-an
cd ten-du-an
rmdir /s /q .git
git init
```

**macOS / Linux:**
```bash
git clone --depth 1 https://github.com/dducnv/streamlit-structure.git ten-du-an
cd ten-du-an
rm -rf .git
git init
```

Ghi chú:
- `--depth 1`: chỉ tải bản mới nhất, nhanh hơn. Xoá `.git` rồi `git init` = bắt đầu Git mới hoàn toàn của riêng bạn.
- Muốn đưa tool lên GitHub riêng: tạo repo trống trên GitHub, rồi `git remote add origin <link-repo-cua-ban>`.
- Máy chưa có Git? Vào trang repo trên GitHub, bấm **Code → Download ZIP**, giải nén và đổi tên thư mục thành `ten-du-an`. Cách này cũng không dính gì tới repo gốc.
- **Windows:** đặt thư mục ở đường dẫn ngắn, **không nằm trong OneDrive** (như `C:\Projects\ten-du-an\` ở trên). Desktop và Documents thường bị OneDrive đồng bộ, dễ làm lỗi cài đặt.
- Không muốn gõ lệnh? Nhờ AI: *"Clone https://github.com/dducnv/streamlit-structure.git vào C:\Projects\ten-du-an, xoá thư mục .git rồi git init lại."*

## 2. CHẠY TOOL (1-CLICK)

| Máy | Cách chạy |
|---|---|
| **Windows** | Nháy đúp **`run.bat`** |
| **macOS / Linux** | Mở Terminal tại thư mục, gõ `./run.sh` |

Lần đầu mất vài phút để cài đặt; các lần sau mở gần như ngay. Script tự động:
- Tìm Python 3.10+ trên máy. Chưa có thì **hỏi bạn** có muốn cài Python 3.12 tự động không (Windows dùng `winget`).
- Tạo môi trường riêng `.venv` và cài thư viện (chỉ cài lại khi `requirements.txt` thay đổi).
- Tạo file cấu hình `config/.env` và mở tool trên trình duyệt.

Gặp lỗi? Copy thông báo lỗi trong cửa sổ đen gửi cho AI kèm câu:
> *"Đọc contexts/rules/environment_setup.md và sửa lỗi này giúp tôi."*

## 3. XÂY TOOL BẰNG AI

Mở thư mục tool bằng công cụ AI của bạn rồi mô tả tool muốn làm. AI tự đọc quy tắc trong `AGENTS.md`.

**Mẫu prompt khởi tạo:**
> *"Tôi muốn làm tool tạo video ngắn: tôi nhập kịch bản và chọn giọng đọc, tool gọi API tạo video rồi cho tôi tải file MP4 về."*

**Mẫu prompt chỉnh sửa:**
> *"Thêm nút xuất file Excel và bộ lọc theo khoảng ngày ở thanh bên."*

**Mẫu prompt sửa lỗi:**
> *"Bấm nút Tạo video thì báo lỗi, kiểm tra và sửa giúp tôi."*

Tool mới có sẵn trang **"Ví dụ: Tạo link UTM"** để bạn xem thử một tool hoàn chỉnh. AI sẽ ẩn trang này khi bắt đầu làm tool của bạn.

## 4. API KEY & BẢO MẬT

- Điền key vào **`config/.env`** (mở bằng Notepad). File này **không** được đưa lên Git.
- Không dán key vào code hay gửi key trong khung chat công khai.
- Nếu đưa tool lên một link chung cho nhiều người dùng: phải có đăng nhập/mật khẩu, nếu không ai có link cũng dùng được key (và tiêu tiền) của bạn. Xem `contexts/rules/security_rules.md`.
- Deploy lên Streamlit Community Cloud: vào **Settings → Secrets** của app, dán nội dung `config/.env` (cú pháp TOML).

---

## CẤU TRÚC THƯ MỤC

```
tool-cua-ban/
├── run.bat / run.sh        # Nháy đúp để chạy
├── AGENTS.md / CLAUDE.md   # Quy tắc cho AI
├── app.py                  # Khai báo các màn hình (PAGES)
├── config/                 # settings.py, .env.example, .env (key thật, không lên Git)
├── src/
│   ├── pages/              # Mỗi file = 1 màn hình của tool
│   ├── components/         # Khối giao diện dùng lại
│   ├── services/           # Gọi API, xử lý dữ liệu
│   └── utils/              # Session state, khối UI chung
├── scripts/                # bootstrap.py (chuẩn bị máy), check.py (AI tự kiểm tra)
├── contexts/               # Bộ nhớ cho AI: quy tắc + nhật ký tính năng
├── data/                   # Dữ liệu tĩnh / mẫu
└── outputs/                # File tool sinh ra (video, ảnh, CSV) — không lên Git
```

Chi tiết cho AI: `contexts/rules/architecture_map.md`.

## DÀNH CHO NGƯỜI BẢO TRÌ KHUNG

- Yêu cầu Python ≥ 3.10 (khuyên 3.12), Streamlit ≥ 1.60 (bản có sẵn skill `developing-with-streamlit` cho AI).
- `scripts/bootstrap.py` chép skill đó vào `.claude/skills/` và `.agents/skills/` (chép thật, không symlink để chạy được trên Windows).
- `scripts/check.py` kiểm tra cú pháp và chạy thử mọi màn hình bằng `streamlit.testing` — chạy trước khi phát hành khung.
- `.gitattributes` giữ CRLF cho `run.bat` (thiếu CRLF thì `.bat` chạy sai).
