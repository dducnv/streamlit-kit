"""Cho người dùng thấy vì sao tin được tool (ĐỀ XUẤT — chỉ thêm vào app.py khi người dùng đồng ý, AGENTS.md mục 4):
- show_verification(): kết quả kiểm tra với dữ liệu mẫu (data/samples/ket_qua_kiem_tra.json, do scripts/expect.py ghi).
- show_sources(): nguồn tài liệu của công thức / ngưỡng (data/sources.json) + dòng lưu ý.
Chưa có file -> không hiện gì."""
import json
from datetime import date

import streamlit as st

from config.settings import DATA_DIR
from src.utils.ui import text

RESULT_FILE = DATA_DIR / "samples" / "ket_qua_kiem_tra.json"
SOURCES_FILE = DATA_DIR / "sources.json"


def _load(path=RESULT_FILE):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def show_verification() -> None:
    """app.py gọi một lần: khung nhỏ ở thanh bên "Đã kiểm tra kết quả: 5/5 đạt", mở ra xem từng phép thử."""
    records = _load()
    if not records:
        return
    passed = sum(r.get("passed", 0) for r in records.values())
    total = sum(r.get("total", 0) for r in records.values())
    good = passed == total
    days = [r.get("checked_on", "") for r in records.values() if r.get("checked_on")]
    day = date.fromisoformat(min(days)).strftime("%d/%m/%Y") if days else "?"
    samples = sorted({r["sample"] for r in records.values() if r.get("sample")})
    sample = f" ({', '.join(samples)})" if samples else ""
    label = text("verified_ok" if good else "verified_bad", passed=str(passed), total=str(total))
    cols = text("verified_cols").split("|")
    with st.sidebar.expander(label, icon=":material/verified:" if good else ":material/error:"):
        st.caption(text("verified_note", day=day, sample=sample))
        rows = [{cols[0]: c["name"], cols[1]: c["expected"], cols[2]: c["actual"], cols[3]: c["ok"]}
                for record in records.values() for c in record.get("cases", [])]
        st.dataframe(rows, hide_index=True, width="stretch")


def show_sources(disclaimer: str = "") -> None:
    """Thanh bên: "Nguồn tài liệu (3)" — tên, tổ chức, năm, dùng cho gì, link, ai đã duyệt. disclaimer: dòng lưu ý."""
    sources = _load(SOURCES_FILE)
    if disclaimer:
        st.sidebar.caption(f":material/info: {disclaimer}")
    if not isinstance(sources, list) or not sources:
        return
    with st.sidebar.expander(text("sources", n=str(len(sources))), icon=":material/menu_book:"):
        for item in sources:
            title = f"[{item.get('title', '?')}]({item['url']})" if item.get("url") else item.get("title", "?")
            meta = ", ".join(str(x) for x in (item.get("org"), item.get("year")) if x)
            st.markdown(f"**{title}**" + (f" — {meta}" if meta else ""))
            if item.get("used_for"):
                st.caption(f"{text('used_for')}: {item['used_for']}")
            if item.get("reviewed_by"):
                st.caption(text("reviewed", who=item["reviewed_by"], day=item.get("reviewed_on", "?")))
            else:
                st.caption(text("not_reviewed"))
