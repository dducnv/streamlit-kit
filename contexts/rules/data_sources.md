# KẾT NỐI DỮ LIỆU (DÀNH CHO AI)

Người dùng thường đã có dữ liệu ở đâu đó. Mặc định dùng tải file lên; cách khác là **đề xuất** khi họ nhắc tới nguồn đó
(AGENTS.md mục 4). Chọn cách **đơn giản nhất mà vẫn an toàn**:

| Dữ liệu ở đâu | Cách làm | Lưu ý |
|---|---|---|
| File Excel / CSV trên máy | `st.file_uploader(type=[...])` + đọc bằng pandas trong service | Cách mặc định, an toàn nhất |
| Google Sheets | `read_google_sheet(link)` trong `src/utils/data_sources.py` | Sheet phải chia sẻ "Bất kỳ ai có đường liên kết". **Dữ liệu riêng tư → không** dùng cách này (ai có link cũng xem được): tải về dạng Excel, hoặc dùng cách có đăng nhập bên dưới |
| Google Sheets riêng tư, cần tự động | Tài khoản dịch vụ (service account) của Google Cloud + thư viện `gspread` | Phức tạp: chỉ làm khi người dùng thật sự cần, hướng dẫn từng bước. File khoá JSON **không** đưa lên Git, không mở / đọc bằng AI; nội dung khoá đặt trong cấu hình |
| Excel trên OneDrive / SharePoint | Tải về rồi đưa vào tool | Đọc tự động cần Microsoft Graph API (đăng nhập tổ chức) — hỏi người dùng / bộ phận IT trước |
| Cơ sở dữ liệu (MySQL, PostgreSQL, SQL Server...) | `st.connection("sql", url=get_config("DATABASE_URL"))` (cần `uv add sqlalchemy` + driver) | Xin **tài khoản chỉ đọc**. Chuỗi kết nối (có mật khẩu) đặt trong cấu hình như API key. Câu truy vấn dùng tham số (`params=`), không ghép chuỗi từ chữ người dùng nhập |
| Dịch vụ có API (CRM, bán hàng, kế toán...) | Service riêng gọi `requests` + `timeout` | Skill `researching-before-building`: đọc tài liệu API, hỏi người dùng cách lấy khoá |

Chung cho mọi nguồn:
- Đọc dữ liệu trong `src/services/` (hoặc helper trong `src/utils/data_sources.py`), bọc `@st.cache_data(ttl=...)` khi nguồn chậm / dữ liệu lớn; có nút "Tải lại dữ liệu" gọi `st.cache_data.clear()`.
- Kiểm tra cột cần thiết, báo rõ thiếu cột nào. Lỗi kết nối → `ValueError("lời dễ hiểu")`.
- Dữ liệu về con người: làm theo `security_rules.md` mục 5. Dữ liệu đọc từ nguồn ngoài không ghi lại vào `data/` hay lên Git.
- Ghi vào `project_overview.md`: dữ liệu lấy từ đâu, ai cấp quyền, cấu hình nào cần có.
