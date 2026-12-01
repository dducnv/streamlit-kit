"""Điểm khởi chạy: chỉ cấu hình trang + khai báo danh sách màn hình. Không viết tính năng ở đây."""
import streamlit as st

from config.settings import APP_ICON, APP_TITLE
from src.utils.state_manager import init_session_state

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")
init_session_state()

PAGES = [
    st.Page("src/pages/home.py", title="Trang chính", icon=":material/home:", default=True),
    # TRANG VÍ DỤ — AI xoá dòng dưới khi bắt đầu xây tool thật (xem AGENTS.md mục 5)
    st.Page("src/pages/example_utm.py", title="Ví dụ: Tạo link UTM", icon=":material/link:"),
]

st.navigation(PAGES, position="sidebar" if len(PAGES) > 1 else "hidden").run()
