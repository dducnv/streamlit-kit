"""Quản lý st.session_state tập trung.

Mọi biến state của app PHẢI khai báo giá trị mặc định trong DEFAULTS bên dưới.
app.py gọi init_session_state() một lần trước khi hiển thị trang, nên không bao giờ bị KeyError.
"""
from typing import Any

import streamlit as st

DEFAULTS: dict[str, Any] = {
    # Trang ví dụ (src/pages/example_utm.py) — xoá cùng trang ví dụ khi không cần nữa
    "example_utm_result": None,
}


def init_session_state() -> None:
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_state(key: str, default: Any = None) -> Any:
    return st.session_state.get(key, default)


def set_state(key: str, value: Any) -> None:
    st.session_state[key] = value
