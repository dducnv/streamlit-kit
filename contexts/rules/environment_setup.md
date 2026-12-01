# THIẾT LẬP MÔI TRƯỜNG & XỬ LÝ LỖI (DÀNH CHO AI AGENT)

Người dùng không biết code và đa số dùng **Windows**. AI tự thiết lập và tự sửa lỗi môi trường theo file này.
Yêu cầu: **Python 3.10 trở lên, khuyên dùng 3.12**. Mọi thư viện nằm trong `.venv/` của thư mục dự án.

Quy ước trong file này:
- `PY` = Python của `.venv`: Windows `.venv/Scripts/python.exe`, macOS/Linux `.venv/bin/python`.
- Lệnh Windows dưới đây viết bằng dấu `/` — chạy được trong **Git Bash** (shell mặc định của Claude Code trên Windows) và **PowerShell**.
  Riêng **cmd** phải đổi sang dấu `\` (vd `.venv\Scripts\python.exe scripts\check.py`).

---

## 1. Kiểm tra nhanh môi trường

```
# Windows
.venv/Scripts/python.exe --version
.venv/Scripts/python.exe scripts/check.py

# macOS / Linux
.venv/bin/python --version
.venv/bin/python scripts/check.py
```

Cả hai chạy được → môi trường ổn, không cần làm gì thêm. Lỗi → làm mục 2 hoặc tra bảng mục 4.

---

## 2. Thiết lập từ đầu trên Windows (từng bước, AI tự chạy)

1. **Tìm Python phù hợp:**
   ```
   py -0p
   ```
   Lệnh liệt kê các bản Python đã cài. Có 3.10 trở lên → dùng `py -3.12` (hoặc bản ≥3.10 có sẵn) ở bước 3.
   Nếu `py` không tồn tại, thử `python --version`. Nếu hiện thông báo mở Microsoft Store → xem mục 4, lỗi số 1.

2. **Chưa có Python → hỏi người dùng rồi mới cài:**
   ```
   winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
   ```
   Sau khi cài, terminal hiện tại chưa nhận PATH mới → gọi thẳng:
   `"%LOCALAPPDATA%\Programs\Python\Python312\python.exe"` (cmd) hoặc
   `& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"` (PowerShell) hoặc
   `"$LOCALAPPDATA/Programs/Python/Python312/python.exe"` (Git Bash).
   Không có `winget` → hướng dẫn người dùng tải tại https://www.python.org/downloads/ và **tích "Add python.exe to PATH"**.

3. **Tạo môi trường ảo:**
   ```
   py -3.12 -m venv .venv
   ```

4. **Cài thư viện + chuẩn bị máy:**
   ```
   .venv/Scripts/python.exe -m pip install --upgrade pip
   .venv/Scripts/python.exe -m pip install -r requirements.txt
   .venv/Scripts/python.exe scripts/bootstrap.py
   ```
   `bootstrap.py` tạo `config/.env`, thư mục `outputs/`, chép skill Streamlit cho AI, và tắt câu hỏi email của Streamlit.

5. **Kiểm tra:** `.venv/Scripts/python.exe scripts/check.py`

6. **Mở app:** bảo người dùng nháy đúp `run.bat`.
   Nếu AI cần tự chạy server để thử: chạy nền
   `.venv/Scripts/python.exe -m streamlit run app.py --server.headless true`
   và **tắt đúng tiến trình đó** khi xong (dùng chức năng dừng tác vụ nền của công cụ AI; hoặc tìm PID bằng
   `netstat -ano | findstr :8501` rồi `taskkill /PID <pid> /F`). Thường không cần: `check.py` là đủ.

> `run.bat` làm tự động toàn bộ các bước trên (kể cả hỏi cài Python bằng winget, tự tạo lại `.venv` khi bị hỏng, chỉ cài lại thư viện khi `requirements.txt` thay đổi). Người dùng chỉ cần nháy đúp nó.

## 3. Thiết lập trên macOS / Linux

```
python3.12 -m venv .venv        # hoặc python3 nếu bản >= 3.10
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/bootstrap.py
.venv/bin/python scripts/check.py
```
Chưa có Python: macOS dùng `brew install python@3.12` (hỏi người dùng trước). Người dùng mở app bằng `./run.sh`.

---

## 4. Bảng xử lý lỗi thường gặp (Windows)

| # | Thông báo / Hiện tượng | Nguyên nhân | Cách sửa |
|---|---|---|---|
| 1 | `Python was not found; run without arguments to install from the Microsoft Store` hoặc gõ `python` thì mở Store | Lệnh `python` là lối tắt giả của Windows | Dùng `py` thay `python`. Chưa có Python thì cài như mục 2. Có thể tắt lối tắt: Settings → Apps → Advanced app settings → App execution aliases → tắt `python.exe`, `python3.exe` |
| 2 | `running scripts is disabled on this system` (khi chạy `Activate.ps1`) | PowerShell chặn script | **Không activate.** Gọi thẳng `.venv/Scripts/python.exe`. Không đổi Execution Policy của máy |
| 3 | `'streamlit' is not recognized` / `'pip' is not recognized` | Gọi lệnh trần ngoài venv | Dùng `.venv/Scripts/python.exe -m streamlit ...` / `-m pip ...` |
| 4 | `No module named ...` | Thư viện chưa cài vào `.venv` | Thêm vào `requirements.txt` (có khoảng phiên bản) rồi `-m pip install -r requirements.txt` |
| 5 | `SSL: CERTIFICATE_VERIFY_FAILED` khi `pip install` hoặc gọi API | Mạng công ty kiểm tra SSL / proxy | Hỏi người dùng. Thử `.venv/Scripts/python.exe -m pip install pip-system-certs` (dùng chứng chỉ của Windows). Có proxy: thêm `--proxy http://host:port`. Không tắt kiểm tra SSL trong code |
| 6 | `ProxyError`, `Read timed out` khi cài | Mạng chậm / proxy | Chạy lại; thêm `--timeout 120`; hỏi IT địa chỉ proxy |
| 7 | `error: Microsoft Visual C++ 14.0 or greater is required` | Thư viện không có bản dựng sẵn cho Python đang dùng | Dùng Python 3.12; chọn phiên bản thư viện có bản dựng sẵn (wheel). Không bắt người dùng cài Build Tools trừ khi bắt buộc |
| 8 | `OSError` đường dẫn quá dài / `FileNotFoundError` trong `.venv` | Thư mục dự án nằm quá sâu | Chuyển dự án ra `C:\Projects\<ten-tool>\`, xoá `.venv`, chạy lại `run.bat` |
| 9 | Cài/chạy rất chậm, file bị khoá, `.venv` lỗi ngẫu nhiên | Thư mục nằm trong OneDrive (Desktop/Documents thường bị đồng bộ) | Chuyển dự án ra `C:\Projects\<ten-tool>\` |
| 10 | `Access is denied` với file trong `.venv\Scripts\` | Phần mềm diệt virus chặn | Nhờ người dùng/IT cho phép thư mục dự án; tạo lại `.venv` |
| 11 | `.venv` chạy lỗi sau khi gỡ/nâng cấp Python | `.venv` trỏ tới Python cũ | Xoá thư mục `.venv` rồi chạy lại `run.bat` (run.bat cũng tự phát hiện và tạo lại) |
| 12 | Port 8501 đang bận | Đã có app khác chạy | Streamlit tự chuyển sang 8502...; hoặc đóng cửa sổ app cũ; hoặc `--server.port 8502` |
| 13 | Tiếng Việt bị lỗi trong cửa sổ đen (cmd) | Bảng mã console | Bỏ qua được (app trên trình duyệt vẫn đúng). Muốn sửa: `chcp 65001` hoặc đặt biến `PYTHONUTF8=1` |
| 14 | Mở file CSV bằng Excel bị lỗi font tiếng Việt | Thiếu BOM | Xuất CSV với `encoding="utf-8-sig"` |
| 15 | `run.bat` báo lỗi lạ kiểu `The system cannot find the batch label` | File `run.bat` bị đổi xuống dòng sang LF | Chuyển lại CRLF (repo có `.gitattributes` giữ CRLF cho `.bat`) |
| 16 | Cần `ffmpeg` (tool video/âm thanh) | Không cài qua pip được | Hỏi người dùng rồi `winget install -e --id Gyan.FFmpeg`; mở terminal mới để nhận PATH. Kiểm tra: `ffmpeg -version` |

---

## 5. Không được làm

- Không `pip install` vào Python toàn máy, không dùng `sudo pip`.
- Không đổi Execution Policy, không sửa registry, không tắt antivirus.
- Không tắt kiểm tra SSL (`verify=False`) để "chữa cháy".
- Không xoá file của người dùng ngoài `.venv` / `__pycache__` khi sửa lỗi môi trường.
