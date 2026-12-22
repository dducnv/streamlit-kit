"""Các khối giao diện dùng chung để mọi màn hình trông đồng bộ."""
import streamlit as st

from config.settings import can_save_config, get_config, save_config

# Chữ có sẵn của kit theo APP_LANG trong config/.env. Ngôn ngữ khác: thêm 1 mục mới (cùng các khoá) hoặc dùng "en".
TEXTS = {
    "vi": {
        "server_missing": "Tool chưa được cấu hình: {names}. Hãy báo người quản lý tool thêm khoá này "
                          "vào cấu hình máy chủ (Environment Variables) rồi khởi động lại.",
        "need_key_title": "Cần khoá truy cập để dùng tool",
        "need_key_body": "Tool cần **{names}** để hoạt động. Dán vào ô dưới rồi bấm **Lưu** — chỉ cần làm một lần.",
        "save": "Lưu",
        "fill_all": "Hãy điền đủ các ô.",
        "save_failed": "Không lưu được vào config/.env: {error}",
        "saved_where": "Khoá được lưu trong file `config/.env` trên máy này, không đưa lên Git.",
        "ready": "Ứng dụng đã sẵn sàng. Hãy mô tả công cụ bạn muốn cho AI để bắt đầu xây dựng.",
        "verified_ok": "Đã kiểm tra kết quả: {passed}/{total} đạt",
        "verified_bad": "Có phép thử chưa đạt: {passed}/{total}",
        "verified_note": "Lần gần nhất: {day}. Tool được chạy với dữ liệu mẫu có đáp án biết trước{sample}.",
        "verified_cols": "Phép thử|Mong đợi|Tool ra|Đạt",
        "sources": "Nguồn tài liệu ({n})", "used_for": "Dùng cho", "reviewed": "Đã được {who} duyệt ngày {day}",
        "not_reviewed": "Chưa có chuyên gia duyệt",
    },
    "en": {
        "server_missing": "This tool is missing: {names}. Ask the tool's administrator to add it to the "
                          "server configuration (Environment Variables) and restart.",
        "need_key_title": "An access key is needed to use this tool",
        "need_key_body": "This tool needs **{names}** to work. Paste it below and click **Save** — you only do this once.",
        "save": "Save",
        "fill_all": "Please fill in every field.",
        "save_failed": "Could not save to config/.env: {error}",
        "saved_where": "The key is stored in `config/.env` on this computer and is never uploaded to Git.",
        "ready": "The app is ready. Describe the tool you want to your AI assistant to start building.",
        "verified_ok": "Results checked: {passed}/{total} passed",
        "verified_bad": "Some checks failed: {passed}/{total}",
        "verified_note": "Last run: {day}. The tool was run on sample data with known answers{sample}.",
        "verified_cols": "Check|Expected|Tool gave|Passed",
        "sources": "Sources ({n})", "used_for": "Used for", "reviewed": "Reviewed by {who} on {day}",
        "not_reviewed": "Not yet reviewed by an expert",
    },
}


def text(key: str, table: dict | None = None, **values: str) -> str:
    """Chữ có sẵn của kit theo APP_LANG (mặc định vi; ngôn ngữ chưa có dùng en). table: bảng chữ khác cùng kiểu TEXTS."""
    table = table or TEXTS
    lang = get_config("APP_LANG", "vi").strip().lower()
    return table.get(lang, table["en"])[key].format(**values)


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
            text("server_missing", names=names),
            icon=":material/key:",
        )
        st.stop()

    with st.container(border=True):
        st.subheader(f":material/key: {text('need_key_title')}")
        st.write(text("need_key_body", names=names))
        if help_text:
            st.caption(help_text)
        with st.form("config_form"):
            inputs = {key: st.text_input(labels.get(key, key), type="password", key=f"config_{key}") for key in missing}
            if st.form_submit_button(text("save"), icon=":material/save:", type="primary"):
                filled = {key: value.strip() for key, value in inputs.items() if value.strip()}
                if len(filled) < len(missing):
                    st.error(text("fill_all"))
                else:
                    try:
                        save_config(filled)
                    except OSError as exc:
                        st.error(text("save_failed", error=str(exc.strerror)))
                    else:
                        st.rerun()
        st.caption(text("saved_where"))
    st.stop()
