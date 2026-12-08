"""Các khối giao diện dùng chung để mọi màn hình trông đồng bộ."""
import streamlit as st

from config.settings import can_save_config, get_config, save_config


def page_header(title: str, icon: str, description: str = "") -> None:
    """Tiêu đề chuẩn ở đầu mỗi màn hình. icon dạng ":material/link:"."""
    st.title(f"{icon} {title}")
    if description:
        st.caption(description)


def require_config(*keys: str, labels: dict[str, str] | None = None, help_text: str = "") -> dict[str, str]:
    """Trả về giá trị các key cấu hình. Thiếu key thì hiện ô cho người dùng dán vào rồi dừng màn hình.

    labels: tên dễ hiểu cho từng key, vd {"OPENAI_API_KEY": "Khoá OpenAI"}.
    help_text: hướng dẫn lấy key (Markdown, có thể kèm link).
    Trên máy cá nhân: hiện ô nhập + nút Lưu (ghi vào config/.env). Trên máy chủ: chỉ báo nhờ người quản lý tool.
    """
    values = {key: get_config(key) for key in keys}
    missing = [key for key, value in values.items() if not value]
    if not missing:
        return values

    labels = labels or {}
    names = ", ".join(labels.get(key, key) for key in missing)
    if not can_save_config():
        st.warning(
            f"Tool chưa được cấu hình: {names}. Hãy báo người quản lý tool thêm khoá này "
            "vào cấu hình máy chủ (Environment Variables) rồi khởi động lại.",
            icon=":material/key:",
        )
        st.stop()

    with st.container(border=True):
        st.subheader(":material/key: Cần khoá truy cập để dùng tool")
        st.write(f"Tool cần **{names}** để hoạt động. Dán vào ô dưới rồi bấm **Lưu** — chỉ cần làm một lần.")
        if help_text:
            st.caption(help_text)
        with st.form("config_form"):
            inputs = {key: st.text_input(labels.get(key, key), type="password", key=f"config_{key}") for key in missing}
            if st.form_submit_button("Lưu", icon=":material/save:", type="primary"):
                filled = {key: value.strip() for key, value in inputs.items() if value.strip()}
                if len(filled) < len(missing):
                    st.error("Hãy điền đủ các ô.")
                else:
                    try:
                        save_config(filled)
                    except OSError as exc:
                        st.error(f"Không lưu được vào config/.env: {exc.strerror}")
                    else:
                        st.rerun()
        st.caption("Khoá được lưu trong file `config/.env` trên máy này, không đưa lên Git.")
    st.stop()
