"""Điểm khởi chạy: chỉ cấu hình trang + khai báo danh sách màn hình. Không viết tính năng ở đây."""
import streamlit as st

from config.settings import get_config
from src.utils.state_manager import init_session_state

st.set_page_config(
    page_title=get_config("APP_TITLE", "Streamlit Tool"),
    page_icon=get_config("APP_ICON", ":material/apps:"),
    layout="wide",
)
init_session_state()

PAGES = [
    st.Page("src/pages/home.py", title="Trang chính", icon=":material/home:", default=True),
]

st.navigation(PAGES, position="sidebar" if len(PAGES) > 1 else "hidden").run()
