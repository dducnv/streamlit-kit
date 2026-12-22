# CHIA SẺ TOOL CHO CẢ NHÓM — ĐĂNG NHẬP, PHÂN QUYỀN, NHẬT KÝ (DÀNH CHO AI)

Chỉ làm khi người dùng **đã đồng ý** (AGENTS.md mục 4). Đưa tool lên máy chủ: `deploy_coolify.md`.
Khung đã có sẵn phần đăng nhập (`src/auth/`), **không viết lại**. Bật trong `app.py` (sau `init_session_state()`):

```python
from src.auth import admin_pages, require_login
require_login()                     # trước PAGES
pages = PAGES + admin_pages()       # màn hình "Người dùng" cho quản trị viên
st.navigation(pages, position="sidebar" if len(pages) > 1 else "hidden").run()
```
Thêm `APP_AUTH="off"` vào `config/.env.example` (máy cá nhân không hỏi đăng nhập; bật thật theo mục 2). `check.py` tự mở thử màn hình đăng nhập khi `app.py` có `require_login()`.

## 1. Chọn kiểu đăng nhập — `APP_AUTH`

| `APP_AUTH` | Khi nào | Người dùng thấy gì |
|---|---|---|
| `off` (mặc định) | Chạy trên máy cá nhân | Không đăng nhập |
| `password` | **Khuyên dùng** khi chia sẻ cho nhóm | Màn hình đăng nhập; mỗi người một tài khoản; quản trị viên có màn hình "Người dùng" (tạo / khoá / đặt lại mật khẩu, xem nhật ký, tải nhật ký CSV) |
| `proxy` | Đã đặt mật khẩu chung ở Coolify (HTTP Basic Authentication) | Hộp mật khẩu của trình duyệt; tool không biết ai là ai |

Giá trị gõ nhầm được coi như `password` (không vô tình mở tool). Tool trên máy chủ để `off` → thanh bên nhắc người quản lý.

## 2. Bật `password`

1. Trên máy chủ (Coolify → Environment Variables): `APP_AUTH=password`, `APP_ADMIN_PASSWORD=<mật khẩu mạnh, ≥ 8 ký tự>`, tuỳ chọn `APP_ADMIN_USER` (mặc định `admin`). Trên máy: `scripts/save_key.py APP_AUTH password`; mật khẩu quản trị người dùng tự đặt ở ô hiện ra trên tool.
2. **Bắt buộc** bật Persistent Storage `/app/outputs` (`deploy_coolify.md` bước 4): tài khoản (`outputs/dang_nhap/`) và nhật ký (`outputs/nhat_ky/`) nằm ở đó, không bật thì mất khi deploy lại.
3. Hướng dẫn người dùng bằng lời thường: đăng nhập bằng `admin` + mật khẩu vừa đặt → màn hình **Người dùng** → tạo tài khoản cho từng người → gửi tên + mật khẩu cho họ (qua kênh riêng).

Hành vi cần biết (nói với người dùng khi liên quan):
- Tải lại trang (F5) phải đăng nhập lại (phiên đăng nhập nằm trong tab trình duyệt).
- Sai mật khẩu 5 lần → tài khoản đó bị chặn 10 phút. Mật khẩu lưu dạng băm, quản trị viên không xem được, chỉ đặt lại được.
- Quản trị viên chính nằm trong cấu hình nên không bị khoá / xoá nhầm; quên mật khẩu thì đổi `APP_ADMIN_PASSWORD` rồi Restart.

## 3. Dùng trong code của tool

```python
from src.auth import current_user_name, log_activity, require_role

require_role("admin")                        # đầu màn hình chỉ dành cho quản trị viên (off / proxy: ai cũng vào)
log_activity("Xuất báo cáo", "tháng 12")      # ở thao tác chính: bấm xử lý, tải file, gọi AI, xoá dữ liệu
ask_ai(..., user=current_user_name())         # sổ chi phí AI ghi theo người
```

- Nhật ký chỉ ghi **thao tác**, không ghi nội dung dữ liệu (tên khách, số tiền, nội dung file).
- Kết quả riêng của từng người (file xuất ra) → đặt tên file theo người dùng / thời gian trong `output_dir(...)`.
- Quyền chỉ có `user` / `admin`. Cần nhóm quyền khác (vd "Quản lý") → hỏi người dùng, rồi thêm có cân nhắc (vai trò mới phải được cả màn hình "Người dùng" hiểu); ghi vào `feature_log.md`.
- Đăng nhập bằng tài khoản Google / Microsoft của công ty (`st.login`, OIDC) làm được nhưng cần quản trị viên IT tạo ứng dụng OAuth — chỉ làm khi người dùng yêu cầu, đọc tài liệu Streamlit trước.
