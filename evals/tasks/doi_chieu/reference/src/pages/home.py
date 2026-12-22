"""Đối chiếu công nợ."""
import streamlit as st

from src.services.reconcile_service import reconcile
from src.utils.ui import page_header

page_header("Đối chiếu công nợ", ":material/compare_arrows:")
company = st.file_uploader("Sổ công nợ của công ty", type=["xlsx"])
customer = st.file_uploader("Bảng đối chiếu khách gửi", type=["xlsx"])
if company and customer:
    try:
        result = reconcile(company, customer)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()
    st.metric("Tổng chênh lệch", f"{result['total']:,.0f} đ")
    st.subheader("Chỉ có ở sổ công ty")
    st.dataframe(result["only_co"], hide_index=True)
    st.subheader("Chỉ có ở bảng của khách")
    st.dataframe(result["only_kh"], hide_index=True)
    st.subheader("Lệch tiền")
    st.dataframe(result["diff"], hide_index=True)
