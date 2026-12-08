"""Màn hình chính của tool. AI thay nội dung file này bằng giao diện tool thật."""
import streamlit as st

from config.settings import get_config
from src.utils.ui import page_header

page_header(get_config("APP_TITLE", "Streamlit Tool"), ":material/apps:")
st.info(
    "Ứng dụng đã sẵn sàng. Hãy mô tả công cụ bạn muốn cho AI để bắt đầu xây dựng.",
    icon=":material/info:",
)
