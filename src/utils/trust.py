"""Cho người dùng thấy tool đã được kiểm tra thế nào: đọc data/samples/ket_qua_kiem_tra.json
(do scripts/verify_*.py ghi qua scripts/expect.py) và hiện ở thanh bên. Chưa có file -> không hiện gì."""
import json
from datetime import date

import streamlit as st

from config.settings import DATA_DIR
from src.utils.ui import text

RESULT_FILE = DATA_DIR / "samples" / "ket_qua_kiem_tra.json"


def _load() -> dict:
    try:
        return json.loads(RESULT_FILE.read_text(encoding="utf-8"))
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
