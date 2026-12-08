# THƯ MỤC LƯU TRỮ DỮ LIỆU LOCAL (DATA STORAGE)

Thư mục này dùng để lưu trữ dữ liệu tĩnh hoặc dữ liệu ứng dụng nhỏ mà không cần cài đặt Cơ sở dữ liệu phức tạp.

## 1. Loại file hỗ trợ
- **File JSON (`.json`)**: Thích hợp cho cấu hình, danh sách bản ghi mẫu, dữ liệu dạng dictionary.
- **File CSV (`.csv`)**: Thích hợp cho bảng số liệu, báo cáo, danh sách (đọc nhanh bằng `pandas`).
- **File SQLite (`.db`)**: Nếu ứng dụng cần lưu trữ dữ liệu có cấu trúc câu hỏi/câu trả lời phức tạp hơn.
- Các file liên quan đến dữ liệu khác như Excel, Word....

## 2. Dữ liệu mẫu để kiểm tra
- `data/samples/`: file mẫu nhỏ (giả hoặc đã ẩn danh) để AI chạy thử và xác thực kết quả của tool. **Không** đặt dữ liệu thật ở đây.

## 3. Lưu ý quan trọng khi dùng Data trong Streamlit
- Nếu dữ liệu chứa thông tin cá nhân (PII) hoặc dữ liệu nhạy cảm, vui lòng thêm tên file vào `.gitignore` để không đẩy lên GitHub.
- Mọi thao tác đọc/ghi file trong folder `data/` NÊN đặt trong `src/services/` để giao diện luôn sạch sẽ và tách biệt.
- File do tool **sinh ra** (video, ảnh, CSV kết quả) lưu vào `outputs/` qua `output_dir()` trong `config/settings.py`, không lưu vào `data/`.
