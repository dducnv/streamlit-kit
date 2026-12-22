"""Nhật ký ai làm gì trên tool: outputs/nhat_ky/<năm-tháng>.jsonl (trên máy chủ nằm trong Persistent Storage).

    from src.auth import log_activity
    log_activity("Tạo báo cáo", "tháng 12, 3 file")     # gọi ở các thao tác chính (bấm nút xử lý, tải file...)

Chỉ ghi THAO TÁC, không ghi nội dung dữ liệu (tên khách, số tiền...) — xem security_rules.md mục 5.
"""
import json
import threading
from datetime import datetime, timedelta

import streamlit as st

from config.settings import output_dir

_LOCK = threading.Lock()


def _current_name() -> str:
    user = st.session_state.get("auth_user") or {}
    return user.get("name", "")


def log_activity(action: str, detail: str = "", user: str | None = None) -> None:
    now = datetime.now()
    entry = {"time": now.strftime("%Y-%m-%d %H:%M:%S"), "user": user if user is not None else _current_name(),
             "action": action, "detail": detail[:200]}
    path = output_dir("nhat_ky") / f"{now:%Y-%m}.jsonl"
    with _LOCK, path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_activity(days: int = 30) -> list[dict]:
    """Các dòng nhật ký trong `days` ngày gần nhất, mới nhất trước."""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    entries = []
    for path in sorted(output_dir("nhat_ky").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("time", "") >= since:
                entries.append(entry)
    return sorted(entries, key=lambda e: e["time"], reverse=True)
