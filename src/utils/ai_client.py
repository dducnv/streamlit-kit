"""Gọi AI trong tool — MỘT chỗ duy nhất, có giới hạn chi phí mỗi ngày. Chi tiết: contexts/rules/ai_in_tool.md

Dùng được mọi dịch vụ có API kiểu "OpenAI-compatible" (POST <AI_BASE_URL>/chat/completions): OpenAI,
Ollama (AI chạy ngay trên máy, dữ liệu không rời máy) và nhiều dịch vụ khác — AI tra tài liệu của dịch vụ để
điền AI_BASE_URL, tên model và giá. Cấu hình: AI_BASE_URL (mặc định OpenAI), AI_API_KEY (AI trên máy thì bỏ trống).

    from src.utils.ai_client import ask_ai
    PRICE = (0.15, 0.60)   # USD / 1 triệu token vào, ra — ghi nguồn: <link trang giá>, ngày tra
    answer = ask_ai("Tóm tắt: ...", system="Bạn là trợ lý kế toán.", model="gpt-4o-mini", price_per_million=PRICE)
"""
from urllib.parse import urlparse

import requests

from config.settings import get_config
from src.utils.ai_budget import check_budget, record_usage
from src.utils.ui import text

DEFAULT_BASE_URL = "https://api.openai.com/v1"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0", "host.docker.internal", "ollama"}

TEXTS = {
    "vi": {
        "401": "Khoá AI không đúng hoặc đã hết hạn. Kiểm tra lại khoá (AI_API_KEY).",
        "404": "Dịch vụ AI không nhận tên model này (có thể model đã bị ngừng). Nhờ AI khám tool để cập nhật.",
        "429": "Dịch vụ AI đang giới hạn số lần gọi hoặc tài khoản đã hết tiền. Đợi một lát rồi thử lại.",
        "500": "Dịch vụ AI đang gặp sự cố. Thử lại sau ít phút.",
        "other": "Dịch vụ AI từ chối yêu cầu (mã {status}).",
        "no_price": "Chưa khai báo giá của model AI nên không tính được hạn mức chi phí (price_per_million).",
        "timeout": "Dịch vụ AI trả lời quá lâu. Thử lại, hoặc gửi ít dữ liệu hơn.",
        "offline": "Không kết nối được dịch vụ AI. {hint}",
        "hint_local": "Kiểm tra Ollama (AI trên máy) đã mở chưa.",
        "hint_cloud": "Kiểm tra kết nối mạng.",
        "bad_reply": "Dịch vụ AI trả về dữ liệu không đọc được.",
    },
    "en": {
        "401": "The AI key is wrong or expired. Check the key (AI_API_KEY).",
        "404": "The AI service does not know this model (it may have been retired). Ask your AI assistant to check up on the tool.",
        "429": "The AI service is rate-limiting requests or the account is out of credit. Wait a moment and try again.",
        "500": "The AI service is having problems. Try again in a few minutes.",
        "other": "The AI service rejected the request (code {status}).",
        "no_price": "The AI model price is not set, so the cost limit cannot be applied (price_per_million).",
        "timeout": "The AI service took too long. Try again, or send less data.",
        "offline": "Could not reach the AI service. {hint}",
        "hint_local": "Check that Ollama (local AI) is running.",
        "hint_cloud": "Check your internet connection.",
        "bad_reply": "The AI service returned data that could not be read.",
    },
}


def ai_base_url() -> str:
    return (get_config("AI_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")


def is_local_ai() -> bool:
    """True khi AI chạy trên máy này / máy chủ nội bộ (vd Ollama): dữ liệu không gửi ra dịch vụ bên ngoài, không tốn phí."""
    return (urlparse(ai_base_url()).hostname or "") in LOCAL_HOSTS


def _error_message(status: int) -> str:
    key = "401" if status in (401, 403) else "404" if status == 404 else "429" if status == 429 else \
        "500" if status >= 500 else "other"
    return text(key, TEXTS, status=str(status))


def ask_ai(prompt: str, *, model: str, price_per_million: tuple[float, float] | None = None, system: str = "",
           user: str = "", timeout: int = 120, extra: dict | None = None) -> str:
    """Gửi một câu hỏi, trả về câu trả lời (chữ). Lỗi -> ValueError với lời nhắn dễ hiểu.

    price_per_million: bắt buộc với dịch vụ trả phí (để tính hạn mức); AI chạy trên máy thì bỏ qua.
    user: tên người dùng (khi bật đăng nhập) để sổ chi tiêu ghi theo người. extra: tham số riêng của dịch vụ.
    """
    local = is_local_ai()
    if not local and price_per_million is None:
        raise ValueError(text("no_price", TEXTS))
    check_budget()
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    key = get_config("AI_API_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        response = requests.post(f"{ai_base_url()}/chat/completions", headers=headers, timeout=timeout,
                                 json={"model": get_config("AI_MODEL") or model, "messages": messages, **(extra or {})})
    except requests.Timeout as exc:
        raise ValueError(text("timeout", TEXTS)) from exc
    except requests.RequestException as exc:
        hint = text("hint_local" if local else "hint_cloud", TEXTS)
        raise ValueError(text("offline", TEXTS, hint=hint)) from exc
    if response.status_code != 200:
        raise ValueError(_error_message(response.status_code))
    try:
        data = response.json()
        answer = data["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise ValueError(text("bad_reply", TEXTS)) from exc
    usage = data.get("usage") or {}
    record_usage(int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0),
                 (0.0, 0.0) if local else price_per_million, user=user)
    return answer.strip()
