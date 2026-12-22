"""Đăng nhập & phân quyền. app.py gọi require_login() trước khi hiện màn hình, và thêm admin_pages() vào PAGES.

APP_AUTH trong cấu hình:
- off (mặc định): không đăng nhập — dùng trên máy cá nhân.
- password: mỗi người một tài khoản; quản trị viên tạo tài khoản ở màn hình "Người dùng", xem nhật ký ai làm gì.
- proxy: mật khẩu đã đặt ở ngoài tool (vd HTTP Basic Authentication của Coolify), tool không hỏi thêm.
Giá trị lạ (gõ nhầm) được coi như password để không vô tình mở tool cho mọi người.
Màn hình chỉ cho một số quyền: gọi require_role("admin") ở đầu file màn hình.
"""
import time

import streamlit as st

from config.settings import can_save_config, get_config
from src.auth.activity import log_activity
from src.auth.texts import TEXTS
from src.auth.users import MIN_PASSWORD, admin_name, authenticate
from src.utils.ui import require_config, text

MAX_FAILS, LOCK_MINUTES = 5, 10


def auth_mode() -> str:
    mode = get_config("APP_AUTH", "off").strip().lower() or "off"
    return mode if mode in ("off", "password", "proxy") else "password"


def current_user() -> dict | None:
    """{"name", "role"} của người đang đăng nhập; None khi chưa đăng nhập hoặc không bật đăng nhập."""
    return st.session_state.get("auth_user")


def current_user_name() -> str:
    return (current_user() or {}).get("name", "")


def require_role(*roles: str) -> None:
    """Đầu màn hình chỉ dành cho một số quyền. Không bật đăng nhập (off / proxy) thì ai cũng vào được."""
    if auth_mode() != "password":
        return
    if (current_user() or {}).get("role") not in roles:
        st.error(text("no_access", TEXTS), icon=":material/block:")
        st.stop()


@st.cache_resource
def _failures() -> dict[str, list[float]]:
    return {}  # tên đăng nhập -> các lần nhập sai gần đây (dùng chung cho mọi phiên trên máy chủ)


def _locked(name: str) -> bool:
    recent = [t for t in _failures().get(name, []) if time.time() - t < LOCK_MINUTES * 60]
    _failures()[name] = recent
    return len(recent) >= MAX_FAILS


def _login_form() -> None:
    _, middle, _ = st.columns([1, 2, 1])
    with middle, st.form("auth_login"):
        st.subheader(f":material/lock: {text('login_title', TEXTS)}")
        name = st.text_input(text("name", TEXTS), key="auth_name")
        password = st.text_input(text("password", TEXTS), type="password", key="auth_password")
        if len(get_config("APP_ADMIN_PASSWORD")) < MIN_PASSWORD:
            st.caption(text("weak_admin", TEXTS))
        if st.form_submit_button(text("login", TEXTS), type="primary", icon=":material/login:"):
            key = name.strip().casefold()
            if _locked(key):
                st.error(text("locked", TEXTS, minutes=str(LOCK_MINUTES)))
                return
            user = authenticate(name, password)
            if not user:
                _failures().setdefault(key, []).append(time.time())
                log_activity(text("ev_failed", TEXTS), user=key)
                st.error(text("wrong", TEXTS))
                return
            st.session_state["auth_user"] = user
            log_activity(text("ev_login", TEXTS), user=user["name"])
            st.rerun()


def _sidebar_user(user: dict) -> None:
    with st.sidebar:
        st.caption(f":material/person: {user['name']}")
        if st.button(text("logout", TEXTS), icon=":material/logout:", key="auth_logout"):
            log_activity(text("ev_logout", TEXTS), user=user["name"])
            st.session_state.pop("auth_user", None)
            st.rerun()


def require_login() -> None:
    mode = auth_mode()
    if mode == "off":
        if not can_save_config():
            st.sidebar.warning(text("open_warning", TEXTS), icon=":material/lock_open:")
        return
    if mode == "proxy":
        return
    user = current_user()
    if user:
        _sidebar_user(user)
        return
    require_config("APP_ADMIN_PASSWORD", labels={"APP_ADMIN_PASSWORD": text("admin_label", TEXTS)},
                   help_text=text("admin_help", TEXTS, admin=admin_name()))
    _login_form()
    st.stop()


def admin_pages() -> list:
    """Màn hình quản lý người dùng — chỉ hiện cho quản trị viên khi APP_AUTH=password."""
    if auth_mode() == "password" and (current_user() or {}).get("role") == "admin":
        return [st.Page("src/auth/admin_page.py", title=text("page", TEXTS), icon=":material/manage_accounts:",
                        url_path="quan-ly-nguoi-dung")]
    return []
