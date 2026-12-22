"""Tổng hợp chấm công."""
import streamlit as st

from src.services.timesheet_service import summarize
from src.utils.ui import page_header

page_header("Tổng hợp chấm công", ":material/schedule:")
file = st.file_uploader("File chấm công", type=["xlsx"])
if file:
    try:
        table = summarize(file)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()
    st.dataframe(table, hide_index=True)
