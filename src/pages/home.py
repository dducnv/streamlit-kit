"""Màn hình chính của tool. AI thay nội dung file này bằng giao diện tool thật."""
import streamlit as st

from config.settings import APP_TITLE
from src.utils.ui import page_header

page_header(APP_TITLE, ":material/apps:")
st.info(
    "Ứng dụng đã sẵn sàng. Hãy mô tả công cụ bạn muốn cho AI để bắt đầu xây dựng.",
    icon=":material/info:",
)
st.caption("Tham khảo trang 'Ví dụ: Tạo link UTM' ở thanh bên để xem một công cụ hoàn chỉnh.")
