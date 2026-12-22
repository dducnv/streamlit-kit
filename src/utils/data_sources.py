"""Đọc dữ liệu từ nơi người dùng đang để sẵn, không cần API key. Cách khác (Excel online, cơ sở dữ liệu):
contexts/rules/data_sources.md.

    from src.utils.data_sources import read_google_sheet
    df = read_google_sheet("https://docs.google.com/spreadsheets/d/<mã>/edit#gid=0")
"""
import io
import re

import pandas as pd
import requests

from src.utils.ui import text

SHEET_ID = re.compile(r"/spreadsheets/d/([\w-]{20,})")
SHEET_GID = re.compile(r"[#&?]gid=(\d+)")
TEXTS = {
    "vi": {
        "not_sheet": "Đây không phải link Google Sheet (cần dạng docs.google.com/spreadsheets/d/...).",
        "offline": "Không kết nối được Google Sheets. Kiểm tra mạng rồi thử lại.",
        "private": "Không đọc được Google Sheet này. Hãy mở Google Sheet → bấm Chia sẻ → mục Quyền truy cập chung "
                   "chọn \"Bất kỳ ai có đường liên kết\" (Người xem). Dữ liệu riêng tư thì đừng chia sẻ công khai: "
                   "tải về dạng Excel rồi đưa vào tool.",
        "refused": "Google Sheets từ chối yêu cầu (mã {status}). Thử lại sau.",
        "empty": "Google Sheet trống hoặc không đọc được dạng bảng.",
    },
    "en": {
        "not_sheet": "This is not a Google Sheet link (expected docs.google.com/spreadsheets/d/...).",
        "offline": "Could not reach Google Sheets. Check your connection and try again.",
        "private": "This Google Sheet cannot be read. Open it → Share → General access: \"Anyone with the link\" "
                   "(Viewer). For private data, do not share publicly: download it as Excel and load that instead.",
        "refused": "Google Sheets rejected the request (code {status}). Try again later.",
        "empty": "The Google Sheet is empty or is not a table.",
    },
}


def google_sheet_csv_url(url: str) -> str:
    """Link Google Sheet (link sửa / link chia sẻ) -> link tải bảng tính dạng CSV."""
    found = SHEET_ID.search(url or "")
    if not found:
        raise ValueError(text("not_sheet", TEXTS))
    gid = SHEET_GID.search(url)
    return (f"https://docs.google.com/spreadsheets/d/{found.group(1)}/export?format=csv"
            + (f"&gid={gid.group(1)}" if gid else ""))


def read_google_sheet(url: str, timeout: int = 30) -> pd.DataFrame:
    """Đọc một trang tính (trang trong link, mặc định trang đầu) của Google Sheet được chia sẻ bằng link."""
    try:
        response = requests.get(google_sheet_csv_url(url), timeout=timeout)
    except requests.RequestException as exc:
        raise ValueError(text("offline", TEXTS)) from exc
    is_html = "text/html" in response.headers.get("Content-Type", "")
    if response.status_code in (401, 403, 404) or is_html:
        raise ValueError(text("private", TEXTS))
    if response.status_code != 200:
        raise ValueError(text("refused", TEXTS, status=str(response.status_code)))
    try:
        return pd.read_csv(io.BytesIO(response.content))
    except Exception as exc:
        raise ValueError(text("empty", TEXTS)) from exc
