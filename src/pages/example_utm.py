"""TRANG VÍ DỤ — một màn hình hoàn chỉnh để AI tham khảo cách viết (form, bảng, lỗi, tải file).

Logic nằm ở src/services/example_utm_service.py. Không import từ file này vào tool thật.
"""
import pandas as pd
import streamlit as st

from src.services import example_utm_service as service
from src.utils.ui import page_header

KEY = "example_utm_"  # tiền tố key của màn hình này, tránh trùng với màn hình khác

page_header(
    "Tạo link UTM",
    ":material/link:",
    "Gắn tham số UTM cho 1 link hoặc hàng loạt link, xuất file CSV.",
)

mode = st.segmented_control(
    "Chế độ", ["Một link", "Hàng loạt"], default="Một link", key=KEY + "mode"
)
normalize = st.toggle(
    "Chuẩn hoá giá trị (bỏ dấu, chữ thường, khoảng trắng thành '-')", value=True, key=KEY + "norm"
)

if mode == "Một link":
    with st.form(KEY + "single_form"):
        url = st.text_input("Link đích", placeholder="https://example.com/landing")
        c1, c2, c3 = st.columns(3)
        source = c1.text_input("utm_source *", placeholder="facebook")
        medium = c2.text_input("utm_medium *", placeholder="cpc")
        campaign = c3.text_input("utm_campaign *", placeholder="Khuyến mãi Tết")
        c4, c5 = st.columns(2)
        term = c4.text_input("utm_term")
        content = c5.text_input("utm_content")
        submitted = st.form_submit_button("Tạo link", icon=":material/link:", type="primary")

    if submitted:
        error = service.validate_url(url)
        if error:
            st.error(error, icon=":material/error:")
        elif not (source and medium and campaign):
            st.error("Cần điền đủ utm_source, utm_medium, utm_campaign.", icon=":material/error:")
        else:
            params = {"utm_source": source, "utm_medium": medium, "utm_campaign": campaign,
                      "utm_term": term, "utm_content": content}
            st.success("Đã tạo link. Bấm biểu tượng sao chép ở góc khung bên dưới.",
                       icon=":material/check_circle:")
            st.code(service.build_utm_url(url, params, normalize), language=None)

else:
    st.caption(
        "Nhập trực tiếp vào bảng, hoặc tải file CSV có các cột: "
        + ", ".join(f"`{c}`" for c in service.INPUT_COLUMNS)
    )
    uploaded = st.file_uploader("Tải file CSV (tuỳ chọn)", type=["csv"], key=KEY + "upload")
    try:
        initial = service.read_uploaded_csv(uploaded) if uploaded else None
    except Exception as exc:  # file sai định dạng -> báo lỗi, không làm sập app
        st.error(f"Không đọc được file: {exc}", icon=":material/error:")
        initial = None
    if initial is None:
        initial = pd.DataFrame([{c: "" for c in service.INPUT_COLUMNS}] * 3)

    edited = st.data_editor(
        initial,
        num_rows="dynamic",
        hide_index=True,
        key=KEY + f"editor_{uploaded.file_id if uploaded else 'blank'}",
        column_config={"url": st.column_config.TextColumn("url", width="large")},
    )

    if st.button("Tạo link hàng loạt", icon=":material/playlist_add_check:", type="primary"):
        st.session_state[KEY + "result"] = service.build_bulk(edited, normalize)

    result = st.session_state[KEY + "result"]
    if result is not None:
        ok = int((result["error"] == "").sum())
        m1, m2 = st.columns(2)
        m1.metric("Link tạo thành công", ok)
        m2.metric("Dòng bị lỗi", len(result) - ok)
        st.dataframe(
            result,
            hide_index=True,
            column_config={"final_url": st.column_config.LinkColumn("final_url")},
        )
        st.download_button(
            "Tải file CSV",
            data=service.to_csv_bytes(result),
            file_name="utm_links.csv",
            mime="text/csv",
            icon=":material/download:",
        )
