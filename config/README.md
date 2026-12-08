# CẤU HÌNH & KHOÁ TRUY CẬP (API KEY)

Folder này chứa cấu hình của tool và các khoá truy cập (API key).

## 1. Các file trong folder `config/`
- `.env.example`: danh sách TÊN các cấu hình (để trống giá trị), được đưa lên Git.
- `.env`: giá trị thật trên máy bạn. Tự tạo khi chạy `run.bat` / `run.sh`. **Không** đưa lên Git.
- `settings.py`: `get_config("TEN_KEY")` đọc cấu hình; `save_config()` lưu khoá vào `.env`; `output_dir()` trả thư mục lưu file kết quả.

## 2. Điền khoá trên máy — không cần mở file
Khi tool cần khoá mà chưa có, màn hình sẽ hiện ô **"Cần khoá truy cập"**: dán khoá vào ô, bấm **Lưu** là xong.
Khoá được ghi vào `config/.env`. Muốn đổi khoá: xoá dòng tương ứng trong `config/.env` (hoặc nhờ AI) rồi tải lại trang để nhập lại.

## 3. (Tuỳ chọn) Khi tool chạy trên máy chủ
Trên máy chủ tool **không** hiện ô nhập khoá; người quản lý tool thêm khoá vào cấu hình máy chủ rồi khởi động lại. AI sẽ hướng dẫn khi cần.
