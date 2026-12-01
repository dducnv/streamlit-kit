"""Quản lý st.session_state tập trung.

DEFAULTS chỉ dành cho DỮ LIỆU của app (kết quả, job id, danh sách...), KHÔNG dành cho key của widget.
- Key của widget (text_input, selectbox... có key=) để Streamlit tự quản lý. Đưa vào DEFAULTS sẽ làm
  mất chữ người dùng đã nhập khi chuyển màn hình. Cần giữ giá trị widget khi chuyển màn hình thì
  truyền persist_state="session" cho widget đó.
- Đọc state bằng st.session_state.get("ten_key") để không bao giờ bị KeyError.
app.py gọi init_session_state() một lần trước khi hiển thị trang.
"""
from typing import Any

import streamlit as st

DEFAULTS: dict[str, Any] = {
    # "ten_key": gia_tri_mac_dinh,
}


def init_session_state() -> None:
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value
