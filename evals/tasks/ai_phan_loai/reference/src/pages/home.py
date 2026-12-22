"""Phân loại phản hồi."""
import streamlit as st

from src.services.feedback_service import classify, read_feedback
from src.utils.ui import page_header, require_config

page_header("Phân loại phản hồi", ":material/reviews:")
keys = require_config("OPENAI_API_KEY", labels={"OPENAI_API_KEY": "Khoá OpenAI"},
                      help_text="Lấy khoá tại https://platform.openai.com/api-keys")
file = st.file_uploader("File phản hồi (CSV)", type=["csv"])
if file:
    try:
        data = read_feedback(file)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()
    st.dataframe(data, hide_index=True)
    if st.button("Phân loại bằng AI", type="primary"):
        try:
            data["Loại"] = classify(data["Nội dung"].tolist(), keys["OPENAI_API_KEY"])
            st.dataframe(data, hide_index=True)
        except ValueError as exc:
            st.error(str(exc))
