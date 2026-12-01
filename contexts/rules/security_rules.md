# QUY TẮC BẢO MẬT & CẤU HÌNH MÔI TRƯỜNG (SECURITY RULES)

File này quy định các tiêu chuẩn bảo mật cho dự án Streamlit. Mọi AI Agent và Developer đều phải tuân thủ nghiêm ngặt.

## 1. Quản lý API Key & Bí mật (Secrets Management)
- **TỔNG KHÔNG**: Không bao giờ viết trực tiếp API key, Password, Token, Database Credentials trong file mã nguồn (`.py`).
- **File `.env`**: Tất cả biến môi trường phải đặt trong file `config/.env` (hoặc `.env` ở root). File này ĐÃ ĐƯỢC THÊM VÀO `.gitignore` và không bao giờ commit lên Git.
- **File mẫu `.env.example`**: Luôn duy trì file `config/.env.example` chứa tên các biến môi trường mà không chứa giá trị thực (chỉ chứa placeholder như `YOUR_API_KEY_HERE`).
- **Streamlit Secrets (`.streamlit/secrets.toml`)**: Khi deploy lên Streamlit Community Cloud, sử dụng `st.secrets` để đọc các cấu hình này.
- **Đọc key qua `get_config("TEN_KEY")`** trong `config/settings.py`. Khi thiếu key, màn hình gọi `missing_config_warning("TEN_KEY")` rồi `st.stop()`.
- **Xác thực API**: Đọc tài liệu API để biết cách xác thực (Bearer Token, API key header...). Chỉ hỏi người dùng khi tài liệu không nói rõ.
- Không in API key ra giao diện, log hay thông báo lỗi.

## 2. Kiểm tra dữ liệu đầu vào (Input Validation)
- Mọi dữ liệu do người dùng nhập qua `st.text_input`, `st.file_uploader` hoặc `st.text_area` đều phải được kiểm tra (sanitized/validated) trước khi xử lý hoặc gửi tới external API.
- Khi upload file trong `st.file_uploader`, chỉ cho phép các extension hợp lệ (ví dụ: `['csv', 'json', 'xlsx']`).

## 3. Xử Lý HTTP Request & SSL Safety
- **Ưu tiên thư viện `requests`**: Khi gọi các external HTTP/HTTPS API, AI phải ưu tiên sử dụng thư viện `requests` (đã nạp trong `requirements.txt`) thay vì `urllib.request` để tránh lỗi chứng chỉ SSL (`SSL: CERTIFICATE_VERIFY_FAILED`) thường gặp trên hệ điều hành macOS.
- **Xử lý timeout & headers**: Tất cả các request đều phải thiết lập `timeout` (ví dụ: `timeout=30`; tác vụ tạo video có thể lâu hơn) và truyền header xác thực theo tài liệu API.
- **Không tắt kiểm tra SSL** (`verify=False`). Gặp lỗi chứng chỉ trên mạng công ty: xem `contexts/rules/environment_setup.md`.

## 4. Khi Deploy Cho Nhiều Người Dùng
- Tool deploy trên Coolify nội bộ: key đặt trong **Environment Variables** của ứng dụng (đọc qua `get_config`), không đưa `config/.env` lên Git.
- Ai có link cũng tiêu được tiền API → bật **HTTP Basic Authentication** của Coolify (General → Security → Authentication) trước khi chia sẻ link. Xem `DEPLOY-COOLIFY.md`.

