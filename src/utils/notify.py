"""Gửi thông báo / kết quả cho người khác: email, Telegram, webhook (Slack, Google Chat...).
ĐỀ XUẤT — chỉ dùng khi người dùng đồng ý (AGENTS.md mục 4). Hướng dẫn lấy khoá: contexts/rules/automation.md

    from src.utils.notify import send_email, send_telegram, send_webhook
    send_email(["ke.toan@congty.vn"], "Báo cáo ngày 22/12", "Tổng doanh thu: ...", [("bao_cao.xlsx", file_bytes)])
    send_telegram("Đã xong báo cáo ngày 22/12")

Cấu hình: SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM | TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID | WEBHOOK_URL.
"""
import mimetypes
import smtplib
import ssl
from email.message import EmailMessage

import requests

from config.settings import get_config
from src.utils.ui import text

TELEGRAM_API = "https://api.telegram.org"
MAX_RECIPIENTS = 50  # gửi hàng loạt dễ bị coi là thư rác / khoá tài khoản
TEXTS = {
    "vi": {
        "missing": "Chưa cấu hình {what}: {keys}.", "too_many": "Mỗi lần gửi tối đa {n} người nhận.",
        "no_to": "Chưa có người nhận.", "mail_login": "Máy chủ email từ chối đăng nhập. Kiểm tra tài khoản và "
        "mật khẩu ứng dụng (Gmail cần mật khẩu ứng dụng, không dùng mật khẩu thường).",
        "mail_failed": "Không gửi được email. Kiểm tra mạng, máy chủ và cổng email.",
        "send_failed": "Không gửi được tin qua {what} (mã {status}). Kiểm tra khoá / mã nhóm chat.",
        "offline": "Không kết nối được {what}. Kiểm tra mạng rồi thử lại.",
    },
    "en": {
        "missing": "{what} is not configured: {keys}.", "too_many": "At most {n} recipients per send.",
        "no_to": "No recipients.", "mail_login": "The mail server rejected the login. Check the account and app "
        "password (Gmail needs an app password, not your normal password).",
        "mail_failed": "Could not send the email. Check the connection, mail server and port.",
        "send_failed": "Could not send via {what} (code {status}). Check the token / chat id.",
        "offline": "Could not reach {what}. Check your connection and try again.",
    },
}


def _need(what: str, *keys: str) -> dict[str, str]:
    values = {key: get_config(key) for key in keys}
    missing = [key for key, value in values.items() if not value]
    if missing:
        raise ValueError(text("missing", TEXTS, what=what, keys=", ".join(missing)))
    return values


def send_email(to: list[str], subject: str, body: str, attachments: list[tuple[str, bytes]] | None = None) -> None:
    """Gửi email (chữ thường) kèm file. Cổng 465: SSL; cổng khác (587): STARTTLS."""
    to = [address.strip() for address in to if address and address.strip()]
    if not to:
        raise ValueError(text("no_to", TEXTS))
    if len(to) > MAX_RECIPIENTS:
        raise ValueError(text("too_many", TEXTS, n=str(MAX_RECIPIENTS)))
    cfg = _need("email", "SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD")
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = get_config("SMTP_FROM") or cfg["SMTP_USER"], ", ".join(to), subject
    message.set_content(body)
    for name, data in attachments or []:
        kind = (mimetypes.guess_type(name)[0] or "application/octet-stream").split("/")
        message.add_attachment(data, maintype=kind[0], subtype=kind[1], filename=name)
    port, context = int(get_config("SMTP_PORT", "587")), ssl.create_default_context()
    try:
        server = smtplib.SMTP_SSL(cfg["SMTP_HOST"], port, timeout=30, context=context) if port == 465 \
            else smtplib.SMTP(cfg["SMTP_HOST"], port, timeout=30)
        with server:
            if port != 465 and server.has_extn("starttls"):
                server.starttls(context=context)
            server.login(cfg["SMTP_USER"], cfg["SMTP_PASSWORD"])
            server.send_message(message)
    except smtplib.SMTPAuthenticationError as exc:
        raise ValueError(text("mail_login", TEXTS)) from exc
    except (smtplib.SMTPException, OSError) as exc:
        raise ValueError(text("mail_failed", TEXTS)) from exc


def _post(what: str, url: str, **kwargs) -> None:
    try:
        response = requests.post(url, timeout=30, **kwargs)
    except requests.RequestException as exc:
        raise ValueError(text("offline", TEXTS, what=what)) from exc
    if response.status_code >= 300:
        raise ValueError(text("send_failed", TEXTS, what=what, status=str(response.status_code)))


def send_telegram(message: str, file: tuple[str, bytes] | None = None) -> None:
    """Gửi tin (tối đa 4096 ký tự, dài hơn sẽ bị cắt) và tuỳ chọn một file tới nhóm / người trong TELEGRAM_CHAT_ID."""
    cfg = _need("Telegram", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")
    base = f"{TELEGRAM_API}/bot{cfg['TELEGRAM_BOT_TOKEN']}"
    _post("Telegram", f"{base}/sendMessage", json={"chat_id": cfg["TELEGRAM_CHAT_ID"], "text": message[:4096]})
    if file:
        _post("Telegram", f"{base}/sendDocument", data={"chat_id": cfg["TELEGRAM_CHAT_ID"]}, files={"document": file})


def send_webhook(message: str, url_key: str = "WEBHOOK_URL") -> None:
    """Gửi {"text": ...} tới địa chỉ webhook (Slack, Google Chat nhận dạng này; dịch vụ khác: tra tài liệu)."""
    _post("webhook", _need("webhook", url_key)[url_key], json={"text": message})
