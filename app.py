"""Điểm khởi chạy: chỉ cấu hình trang + khai báo danh sách màn hình. Không viết tính năng ở đây."""
import streamlit as st

from config.settings import get_config
from src.auth import admin_pages, require_login
from src.utils.state_manager import init_session_state
from src.utils.trust import show_verification

st.set_page_config(
    page_title=get_config("APP_TITLE", "Streamlit Tool"),
    page_icon=get_config("APP_ICON", ":material/apps:"),
    layout="wide",
)
init_session_state()
require_login()  # APP_AUTH=password -> hỏi đăng nhập (contexts/rules/team_sharing.md); mặc định không hỏi
show_verification()  # thanh bên: "Đã kiểm tra kết quả: 5/5 đạt" (scripts/verify_*.py ghi kết quả)

PAGES = [
    st.Page("src/pages/home.py", title="Trang chính", icon=":material/home:", default=True),
]

pages = PAGES + admin_pages()  # màn hình "Người dùng" chỉ hiện cho quản trị viên khi bật đăng nhập
st.navigation(pages, position="sidebar" if len(pages) > 1 else "hidden").run()
