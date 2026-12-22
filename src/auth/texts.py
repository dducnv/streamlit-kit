"""Chữ của phần đăng nhập theo APP_LANG (cùng kiểu TEXTS trong src/utils/ui.py). Dùng: text("key", TEXTS)."""
TEXTS = {
    "vi": {
        "login_title": "Đăng nhập", "name": "Tên đăng nhập", "password": "Mật khẩu", "login": "Đăng nhập",
        "wrong": "Sai tên đăng nhập hoặc mật khẩu.", "locked": "Nhập sai quá nhiều lần. Thử lại sau {minutes} phút.",
        "logout": "Đăng xuất", "no_access": "Bạn không có quyền mở màn hình này.",
        "admin_label": "Mật khẩu quản trị", "weak_admin": "Mật khẩu quản trị ngắn hơn 8 ký tự — người quản lý nên đổi.",
        "admin_help": "Đặt mật khẩu cho tài khoản quản trị \"{admin}\" (ít nhất 8 ký tự). Dùng nó để đăng nhập, "
                      "rồi tạo tài khoản cho từng người ở màn hình Người dùng.",
        "open_warning": "Tool trên máy chủ chưa bật đăng nhập: ai có link cũng dùng được. Người quản lý đặt "
                        "APP_AUTH=password (hoặc APP_AUTH=proxy nếu đã đặt mật khẩu ở Coolify).",
        "page": "Người dùng", "page_desc": "Tạo tài khoản, khoá / mở, đặt lại mật khẩu và xem nhật ký sử dụng.",
        "tab_users": "Tài khoản", "tab_log": "Nhật ký", "role": "Quyền", "active": "Đang mở", "created": "Ngày tạo",
        "roles": "user=Người dùng|admin=Quản trị", "add": "Tạo tài khoản", "added": "Đã tạo tài khoản {name}.",
        "edit": "Sửa tài khoản", "pick": "Chọn người dùng", "new_password": "Mật khẩu mới",
        "reset": "Đặt lại mật khẩu", "lock": "Khoá", "unlock": "Mở khoá", "delete": "Xoá",
        "confirm_delete": "Xoá hẳn tài khoản {name}?", "done": "Đã cập nhật.", "no_users": "Chưa có tài khoản nào.",
        "days": "Khoảng thời gian", "days_fmt": "{n} ngày gần nhất", "who": "Người dùng", "all": "Tất cả",
        "log_cols": "Thời gian|Người dùng|Thao tác|Chi tiết", "download": "Tải nhật ký (CSV)",
        "no_log": "Chưa có hoạt động nào trong khoảng này.",
        "ev_login": "Đăng nhập", "ev_logout": "Đăng xuất", "ev_failed": "Đăng nhập sai",
        "err_name": "Tên đăng nhập cần từ 1 đến 50 ký tự.", "err_reserved": "Tên này dành cho quản trị viên chính.",
        "err_short": "Mật khẩu cần ít nhất {n} ký tự.", "err_exists": "Tên đăng nhập này đã có.",
        "err_missing": "Không tìm thấy người dùng này.",
    },
    "en": {
        "login_title": "Sign in", "name": "Username", "password": "Password", "login": "Sign in",
        "wrong": "Wrong username or password.", "locked": "Too many failed attempts. Try again in {minutes} minutes.",
        "logout": "Sign out", "no_access": "You do not have access to this page.",
        "admin_label": "Administrator password", "weak_admin": "The administrator password is shorter than 8 characters — change it.",
        "admin_help": "Set a password for the administrator account \"{admin}\" (at least 8 characters). Use it to sign in, "
                      "then create an account for each person on the Users page.",
        "open_warning": "This server tool has no sign-in: anyone with the link can use it. The administrator should set "
                        "APP_AUTH=password (or APP_AUTH=proxy if a password is already set in Coolify).",
        "page": "Users", "page_desc": "Create accounts, lock / unlock, reset passwords and see the activity log.",
        "tab_users": "Accounts", "tab_log": "Activity", "role": "Role", "active": "Active", "created": "Created",
        "roles": "user=User|admin=Administrator", "add": "Create account", "added": "Account {name} created.",
        "edit": "Edit account", "pick": "Choose a user", "new_password": "New password",
        "reset": "Reset password", "lock": "Lock", "unlock": "Unlock", "delete": "Delete",
        "confirm_delete": "Delete account {name} permanently?", "done": "Updated.", "no_users": "No accounts yet.",
        "days": "Period", "days_fmt": "Last {n} days", "who": "User", "all": "Everyone",
        "log_cols": "Time|User|Action|Detail", "download": "Download activity (CSV)",
        "no_log": "No activity in this period.",
        "ev_login": "Sign in", "ev_logout": "Sign out", "ev_failed": "Failed sign-in",
        "err_name": "Usernames need 1 to 50 characters.", "err_reserved": "This name is reserved for the main administrator.",
        "err_short": "Passwords need at least {n} characters.", "err_exists": "This username already exists.",
        "err_missing": "User not found.",
    },
}
