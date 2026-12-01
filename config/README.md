# HƯỚNG DẪN CẤU HÌNH & MÔI TRƯỜNG (CONFIG & ENVIRONMENT)

Folder này chứa tất cả các cấu hình môi trường và quản lý biến bí mật (Secrets / API Keys).

## 1. Các file trong folder `config/`
- `.env.example`: File mẫu chứa danh sách các tên biến môi trường.
- `settings.py`: `get_config("TEN_KEY")` đọc cấu hình từ `st.secrets` hoặc `.env`; `output_dir()` trả thư mục lưu file kết quả.

## 2. Cách thiết lập file `.env` cá nhân
1. Lần đầu chạy `run.bat` / `run.sh`, file `config/.env` được tự tạo từ `.env.example`.
2. Mở `config/.env` bằng Notepad và điền giá trị thật:
   ```env
   APP_TITLE="Tool Tạo Video"
   # Điền API Key của bạn (nếu có)
   OPENAI_API_KEY="sk-proj-xxxxxx"
   ```
3. Tải lại trang app để nhận cấu hình mới.
4. File `.env` **TUYỆT ĐỐI KHÔNG COMMIT LÊN GIT** (Đã được `.gitignore` bảo vệ).

## 3. Cấu hình khi Deploy lên Streamlit Community Cloud
Khi đưa app lên cloud của Streamlit:
- Mở Settings của App trên Streamlit Cloud -> chọn **Secrets**.
- Dán nội dung tương tự file `.env` theo cú pháp TOML:
  ```toml
  APP_TITLE = "Tool Tạo Video"
  OPENAI_API_KEY = "sk-proj-xxxxxx"
  ```
- File `config/settings.py` sẽ tự động ưu tiên đọc từ `st.secrets` nếu chạy trên Streamlit Cloud!
