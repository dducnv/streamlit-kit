"""Các khối giao diện dùng chung để mọi màn hình trông đồng bộ."""
import streamlit as st


def page_header(title: str, icon: str, description: str = "") -> None:
    """Tiêu đề chuẩn ở đầu mỗi màn hình. icon dạng ":material/link:"."""
    st.title(f"{icon} {title}")
    if description:
        st.caption(description)


def missing_config_warning(*keys: str) -> None:
    """Báo thiếu API key / cấu hình theo cùng một kiểu ở mọi màn hình."""
    names = ", ".join(f"`{k}`" for k in keys)
    st.warning(
        f"Chưa có cấu hình {names}. Mở file `config/.env` và điền giá trị, "
        "sau đó tải lại trang.",
        icon=":material/key:",
    )
