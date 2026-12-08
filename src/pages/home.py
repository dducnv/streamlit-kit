"""Màn hình chính của tool. AI thay nội dung file này bằng giao diện tool thật."""
import streamlit as st

from config.settings import get_config
from src.utils.ui import page_header, text

page_header(get_config("APP_TITLE", "Streamlit Tool"), ":material/apps:")
st.info(text("ready"), icon=":material/info:")
