"""Hiện trên tool trạng thái việc định kỳ (scripts/run_job.py) + nút "Chạy ngay". ĐỀ XUẤT — contexts/rules/automation.md

    from src.utils.jobs import job_panel
    job_panel("bao_cao_sang", "Báo cáo 8h sáng")
"""
import json
import subprocess
import sys

import streamlit as st

from config.settings import BASE_DIR, output_dir
from src.utils.ui import text

TEXTS = {
    "vi": {"never": "{label}: chưa chạy lần nào.", "ok": "{label}: chạy lúc {time} — {message}",
           "bad": "{label}: lỗi lúc {time} — {message}", "run": "Chạy ngay", "running": "Đang chạy..."},
    "en": {"never": "{label}: has not run yet.", "ok": "{label}: ran at {time} — {message}",
           "bad": "{label}: failed at {time} — {message}", "run": "Run now", "running": "Running..."},
}


def job_status(name: str) -> dict:
    try:
        return json.loads((output_dir("jobs") / f"{name}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def job_panel(name: str, label: str, allow_run: bool = True) -> None:
    """Một dòng trạng thái lần chạy gần nhất; allow_run: nút chạy ngay (chạy đúng lệnh mà lịch hẹn giờ gọi)."""
    status = job_status(name)
    if not status:
        st.caption(text("never", TEXTS, label=label))
    elif status.get("ok"):
        st.success(text("ok", TEXTS, label=label, time=status["last_run"], message=status.get("message", "")),
                   icon=":material/schedule:")
    else:
        st.error(text("bad", TEXTS, label=label, time=status["last_run"], message=status.get("message", "")),
                 icon=":material/error:")
    if allow_run and st.button(text("run", TEXTS), key=f"job_run_{name}", icon=":material/play_arrow:"):
        with st.spinner(text("running", TEXTS)):
            subprocess.run([sys.executable, str(BASE_DIR / "scripts" / "run_job.py"), name], cwd=BASE_DIR,
                           capture_output=True, timeout=3600)
        st.rerun()
