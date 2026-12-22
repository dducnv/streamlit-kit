"""Gộp doanh thu cửa hàng."""
import streamlit as st

from src.services.sales_service import read_files, revenue_by_store
from src.utils.ui import page_header

page_header("Gộp doanh thu cửa hàng", ":material/store:")
files = st.file_uploader("Tải lên các file Excel bán hàng", type=["xlsx"], accept_multiple_files=True)
if files:
    try:
        data = read_files(files)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()
    summary = revenue_by_store(data)
    st.metric("Tổng doanh thu", f"{summary['Doanh thu'].sum():,.0f} đ")
    st.dataframe(summary, hide_index=True)
    st.bar_chart(summary, x="Cửa hàng", y="Doanh thu")
