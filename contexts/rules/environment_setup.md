# THIẾT LẬP MÔI TRƯỜNG & XỬ LÝ LỖI (DÀNH CHO AI AGENT)

Người dùng không biết code và đa số dùng **Windows**. AI tự thiết lập và tự sửa lỗi môi trường theo file này.
Mọi thư viện nằm trong `.venv/` của thư mục dự án.

- **Cách chính — `uv`**: tự tải đúng bản Python ghi trong `.python-version` và cài đúng các phiên bản thư viện đã khoá trong `uv.lock`. Không cần cài Python trước, không cần quyền admin.
- **Cách dự phòng** (máy không tải được `uv`): Python có sẵn từ 3.10 + `pip install -r requirements.txt` (file tự sinh từ `uv.lock`, cùng phiên bản).

Quy ước trong file này:
- `PY` = Python của `.venv`: Windows `.venv/Scripts/python.exe`, macOS/Linux `.venv/bin/python`.
- `UV` = `uv` nếu có trên PATH, không thì `~/.local/bin/uv` (Windows: `%USERPROFILE%\.local\bin\uv.exe`; trong Git Bash / PowerShell gọi `~/.local/bin/uv` được). `run.bat` / `run.sh` cài uv vào đó và **không sửa PATH**.
- Lệnh Windows dưới đây viết bằng dấu `/` — chạy được trong **Git Bash** (shell mặc định của Claude Code trên Windows) và **PowerShell**.
  Riêng **cmd** phải đổi sang dấu `\` (vd `.venv\Scripts\python.exe scripts\check.py`).

---

## 1. Kiểm tra nhanh môi trường

```
UV --version
PY scripts/check.py
```

Cả hai chạy được → môi trường ổn. Lỗi → làm mục 2 (hoặc mục 3 nếu không có uv), hoặc tra bảng mục 4.

---

## 2. Thiết lập từ đầu (mọi hệ điều hành, AI tự chạy)

1. **Có uv chưa:** `uv --version` hoặc `~/.local/bin/uv --version`.
2. **Chưa có → cài uv** vào thư mục người dùng (không cần admin, không sửa PATH — không cần hỏi, là một phần thiết lập của khung):
   ```
   # macOS / Linux
   curl -LsSf https://astral.sh/uv/install.sh | env UV_NO_MODIFY_PATH=1 sh

   # Windows — gõ trong Git Bash
   powershell -NoProfile -ExecutionPolicy Bypass -Command '$env:UV_NO_MODIFY_PATH="1"; irm https://astral.sh/uv/install.ps1 | iex'

   # Windows — gõ trong cmd hoặc PowerShell
   powershell -NoProfile -ExecutionPolicy Bypass -Command "$env:UV_NO_MODIFY_PATH='1'; irm https://astral.sh/uv/install.ps1 | iex"
   ```
   (`-ExecutionPolicy Bypass` chỉ áp dụng cho đúng lệnh đó, không đổi cấu hình máy.) Không tải được → mục 3.
3. **Tạo `.venv` + cài thư viện:** `UV sync` (lần đầu tự tải Python; các lần sau gần như tức thì).
4. **Chuẩn bị máy:** `PY scripts/bootstrap.py` — tạo `config/.env`, thư mục `outputs/`, chép skill Streamlit cho AI, tắt câu hỏi email của Streamlit.
5. **Kiểm tra:** `PY scripts/check.py`
6. **Mở app:** bảo người dùng nháy đúp `run.bat` (Windows) hoặc chạy `./run.sh` (macOS / Linux).
   Nếu AI cần tự chạy server để thử: chạy nền `PY -m streamlit run app.py --server.headless true`
   và **tắt đúng tiến trình đó** khi xong (dùng chức năng dừng tác vụ nền của công cụ AI; hoặc tìm PID bằng
   `netstat -ano | findstr :8501` rồi `taskkill /PID <pid> /F`). Thường không cần: `check.py` là đủ.

> `run.bat` / `run.sh` làm tự động toàn bộ các bước trên: tự cài uv, `uv sync`, tự tạo lại `.venv` bị hỏng, tự dùng cách dự phòng khi không tải được uv. Người dùng chỉ cần nháy đúp.

## 3. Cách dự phòng khi không có uv (mạng công ty chặn tải uv / Python)

`run.bat` / `run.sh` tự chuyển sang cách này (ép dùng: đặt biến `TOOL_NO_UV=1`). AI tự làm tay:

1. **Tìm Python ≥ 3.10:** Windows `py -0p` (liệt kê các bản đã cài; `py` không có thì `python --version` — mở Microsoft Store thì xem lỗi số 1). macOS / Linux `python3 --version`.
2. **Chưa có Python → hỏi người dùng rồi mới cài:**
   Windows `winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements`
   (terminal hiện tại chưa nhận PATH mới → gọi thẳng `"$LOCALAPPDATA/Programs/Python/Python312/python.exe"` trong Git Bash).
   Không có `winget` → hướng dẫn tải tại https://www.python.org/downloads/ và **tích "Add python.exe to PATH"**. macOS: `brew install python@3.12`.
3. **Tạo môi trường + cài thư viện:**
   ```
   py -3 -m venv .venv                     # macOS / Linux: python3 -m venv .venv
   PY -m pip install --upgrade pip
   PY -m pip install -r requirements.txt
   PY scripts/bootstrap.py
   PY scripts/check.py
   ```
   `.venv` cũ do uv tạo không có pip → xoá `.venv` rồi tạo lại như trên.

---

## 4. Bảng xử lý lỗi thường gặp (Windows)

| # | Thông báo / Hiện tượng | Nguyên nhân | Cách sửa |
|---|---|---|---|
| 1 | `Python was not found; run without arguments to install from the Microsoft Store` hoặc gõ `python` thì mở Store | Lệnh `python` là lối tắt giả của Windows | Dùng `UV sync` (uv tự tải Python, không cần lệnh `python`). Cách dự phòng: dùng `py` thay `python`; tắt lối tắt tại Settings → Apps → Advanced app settings → App execution aliases |
| 2 | `running scripts is disabled on this system` (khi chạy `Activate.ps1`) | PowerShell chặn script | **Không activate.** Gọi thẳng `.venv/Scripts/python.exe`. Không đổi Execution Policy của máy |
| 3 | `'streamlit' is not recognized` / `No module named pip` | Gọi lệnh trần ngoài venv / `.venv` do uv tạo không có pip | Dùng `PY -m streamlit ...`. Cài thư viện bằng `UV add` / `UV sync`, không dùng pip |
| 4 | `No module named ...` | Thư viện chưa cài vào `.venv` | Đã có trong `pyproject.toml` → `UV sync`. Chưa có → `UV add "ten-thu-vien"` |
| 5 | `SSL: CERTIFICATE_VERIFY_FAILED` / `invalid peer certificate` khi cài hoặc gọi API | Mạng công ty kiểm tra SSL / proxy | Hỏi người dùng. uv: thêm `--native-tls` (hoặc đặt biến `UV_NATIVE_TLS=1`) để dùng chứng chỉ của Windows. pip: `PY -m pip install pip-system-certs`. Không tắt kiểm tra SSL trong code |
| 6 | `ProxyError`, `Read timed out`, `Failed to fetch` khi cài | Mạng chậm / proxy | Chạy lại. Có proxy: đặt biến `HTTPS_PROXY=http://host:port` (uv và pip đều đọc). Chậm: `UV_HTTP_TIMEOUT=120`. Hỏi IT địa chỉ proxy |
| 7 | `error: Microsoft Visual C++ 14.0 or greater is required` / uv báo phải build từ mã nguồn | Thư viện không có bản dựng sẵn (wheel) cho Python đang dùng | Dùng đúng bản Python trong `.python-version` (`UV sync`). Chọn phiên bản thư viện có bản dựng sẵn. Không bắt người dùng cài Build Tools trừ khi bắt buộc |
| 8 | `OSError` đường dẫn quá dài / `FileNotFoundError` trong `.venv` | Thư mục dự án nằm quá sâu | Chuyển dự án ra `C:\Projects\<ten-tool>\`, xoá `.venv`, chạy lại `run.bat` |
| 9 | Cài/chạy rất chậm, file bị khoá, `.venv` lỗi ngẫu nhiên | Thư mục nằm trong OneDrive (Desktop/Documents thường bị đồng bộ) | Chuyển dự án ra `C:\Projects\<ten-tool>\` |
| 10 | `Access is denied` với file trong `.venv\Scripts\` hoặc `uv.exe` | Phần mềm diệt virus chặn | Nhờ người dùng/IT cho phép thư mục dự án và `%USERPROFILE%\.local\bin`; tạo lại `.venv` |
| 11 | `.venv` chạy lỗi sau khi gỡ/nâng cấp Python, hoặc sau khi khung đổi `.python-version` | `.venv` trỏ tới Python cũ | `UV sync` (tự tạo lại `.venv` đúng bản). Hoặc xoá `.venv` rồi chạy lại `run.bat` |
| 12 | Port 8501 đang bận | Đã có app khác chạy | Streamlit tự chuyển sang 8502...; hoặc đóng cửa sổ app cũ; hoặc `--server.port 8502` |
| 13 | Tiếng Việt bị lỗi trong cửa sổ đen (cmd) | Bảng mã console | Bỏ qua được (app trên trình duyệt vẫn đúng). Muốn sửa: `chcp 65001` hoặc đặt biến `PYTHONUTF8=1` |
| 14 | Mở file CSV bằng Excel bị lỗi font tiếng Việt | Thiếu BOM | Xuất CSV với `encoding="utf-8-sig"` |
| 15 | `run.bat` báo lỗi lạ kiểu `The system cannot find the batch label` | File `run.bat` bị đổi xuống dòng sang LF | Chuyển lại CRLF (repo có `.gitattributes` giữ CRLF cho `.bat`) |
| 16 | Cần `ffmpeg` (tool video/âm thanh) | Không cài qua uv / pip được | Hỏi người dùng rồi `winget install -e --id Gyan.FFmpeg`; mở terminal mới để nhận PATH. Kiểm tra: `ffmpeg -version` |
| 17 | uv báo `Failed to download` khi tải Python | Mạng chặn trang tải Python (GitHub) | Máy đã có đúng bản Python trong `.python-version` thì uv tự dùng. Không có → cách dự phòng (mục 3) |
| 18 | `The lockfile at uv.lock needs to be updated` | `pyproject.toml` đổi mà chưa khoá lại | `UV lock` rồi `UV sync` (`scripts/check.py` cũng tự sửa) |

---

## 5. Không được làm

- Không `pip install` vào Python toàn máy, không dùng `sudo pip`; khi có uv thì không dùng pip trong `.venv`.
- Không sửa tay `uv.lock`, `requirements.txt`; không tự đổi `.python-version` (khung quản lý).
- Không đổi Execution Policy, không sửa registry, không tắt antivirus, không sửa PATH của máy.
- Không tắt kiểm tra SSL (`verify=False`) để "chữa cháy".
- Không xoá file của người dùng ngoài `.venv` / `__pycache__` khi sửa lỗi môi trường.
