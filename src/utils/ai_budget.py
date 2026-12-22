"""Giới hạn chi phí AI mỗi ngày của cả tool (mọi người dùng cộng lại) — ai_client.ask_ai() tự gọi.

Sổ chi tiêu: outputs/ai_usage/<ngày>.json (trên máy chủ nằm trong Persistent Storage nên deploy lại không mất).
Hạn mức: AI_DAILY_LIMIT_USD trong cấu hình (mặc định 2 USD/ngày, 0 = không giới hạn).
"""
import json
import threading
from datetime import date

import streamlit as st

from config.settings import get_config, output_dir
from src.utils.ui import text

DEFAULT_LIMIT = "2"
_LOCK = threading.Lock()  # nhiều người dùng cùng lúc trên một máy chủ -> ghi sổ lần lượt

TEXTS = {
    "vi": {
        "over": "Tool đã dùng hết hạn mức AI hôm nay ({spent} / {limit} USD). Mai dùng tiếp được, "
                "hoặc nhờ người quản lý tăng AI_DAILY_LIMIT_USD.",
        "caption": "Chi phí AI hôm nay: {spent} / {limit} USD",
        "caption_free": "Chi phí AI hôm nay: {spent} USD (không giới hạn)",
    },
    "en": {
        "over": "This tool has used up today's AI budget ({spent} / {limit} USD). Try again tomorrow, "
                "or ask the administrator to raise AI_DAILY_LIMIT_USD.",
        "caption": "AI cost today: {spent} / {limit} USD",
        "caption_free": "AI cost today: {spent} USD (no limit)",
    },
}


def _ledger():
    return output_dir("ai_usage") / f"{date.today().isoformat()}.json"


def _read() -> dict:
    try:
        return json.loads(_ledger().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"total_usd": 0.0, "calls": 0, "by_user": {}}


def daily_limit() -> float:
    try:
        return max(float(get_config("AI_DAILY_LIMIT_USD", DEFAULT_LIMIT)), 0.0)
    except ValueError:
        return float(DEFAULT_LIMIT)


def spent_today() -> float:
    return float(_read().get("total_usd", 0.0))


def check_budget() -> None:
    """Gọi TRƯỚC khi gửi yêu cầu tới AI. Hết hạn mức -> ValueError với lời nhắn dễ hiểu."""
    limit, spent = daily_limit(), spent_today()
    if limit and spent >= limit:
        raise ValueError(text("over", TEXTS, spent=f"{spent:.2f}", limit=f"{limit:.2f}"))


def record_usage(input_tokens: int, output_tokens: int, price_per_million: tuple[float, float], user: str = "") -> float:
    """Cộng chi phí một lần gọi vào sổ hôm nay. price_per_million = (giá 1 triệu token vào, giá 1 triệu token ra) USD."""
    cost = (input_tokens * price_per_million[0] + output_tokens * price_per_million[1]) / 1_000_000
    with _LOCK:
        data = _read()
        data["total_usd"] = round(data.get("total_usd", 0.0) + cost, 6)
        data["calls"] = data.get("calls", 0) + 1
        if user:
            data.setdefault("by_user", {})[user] = round(data["by_user"].get(user, 0.0) + cost, 6)
        _ledger().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return cost


def ai_usage_caption() -> None:
    """Dòng nhỏ dưới nút gọi AI: người dùng biết đã tiêu bao nhiêu."""
    limit, spent = daily_limit(), spent_today()
    if limit:
        st.caption(text("caption", TEXTS, spent=f"{spent:.2f}", limit=f"{limit:.2f}"))
    else:
        st.caption(text("caption_free", TEXTS, spent=f"{spent:.2f}"))
