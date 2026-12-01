"""VÍ DỤ — logic tạo link UTM cho src/pages/example_utm.py. Không import streamlit ở đây — chỉ xử lý dữ liệu, để dễ kiểm tra."""
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import pandas as pd

UTM_FIELDS = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"]
REQUIRED_FIELDS = ["utm_source", "utm_medium", "utm_campaign"]
INPUT_COLUMNS = ["url", *UTM_FIELDS]


def normalize_value(text: str) -> str:
    """'Khuyến Mãi Tết 2026' -> 'khuyen-mai-tet-2026' (bỏ dấu, chữ thường, khoảng trắng thành '-')."""
    text = str(text).strip().replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"\s+", "-", text.lower())
    return re.sub(r"[^a-z0-9_\-.]", "", text)


def validate_url(url: str) -> str | None:
    """Trả về thông báo lỗi, hoặc None nếu URL hợp lệ."""
    parts = urlsplit(str(url).strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return "Link phải bắt đầu bằng http:// hoặc https://"
    return None


def build_utm_url(url: str, params: dict[str, str], normalize: bool = True) -> str:
    """Gắn UTM vào link, giữ nguyên các tham số đang có (UTM cũ bị thay thế)."""
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k not in UTM_FIELDS]
    for field in UTM_FIELDS:
        value = str(params.get(field) or "").strip()
        if value:
            query.append((field, normalize_value(value) if normalize else value))
    return urlunsplit(parts._replace(path=parts.path or "/", query=urlencode(query)))


def build_bulk(rows: pd.DataFrame, normalize: bool = True) -> pd.DataFrame:
    """Tạo link cho cả bảng. Thêm cột 'final_url' và 'error' (rỗng nếu thành công)."""
    rows = rows.reindex(columns=INPUT_COLUMNS).fillna("").astype(str)
    rows = rows[rows["url"].str.strip() != ""].reset_index(drop=True)
    finals, errors = [], []
    for _, row in rows.iterrows():
        missing = [f for f in REQUIRED_FIELDS if not row[f].strip()]
        error = validate_url(row["url"]) or (f"Thiếu {', '.join(missing)}" if missing else None)
        finals.append("" if error else build_utm_url(row["url"], row.to_dict(), normalize))
        errors.append(error or "")
    return rows.assign(final_url=finals, error=errors)


def read_uploaded_csv(file) -> pd.DataFrame:
    """Đọc CSV người dùng tải lên. Cột không có sẽ được thêm rỗng."""
    df = pd.read_csv(file, dtype=str).fillna("")
    df.columns = [c.strip().lower() for c in df.columns]
    if "url" not in df.columns:
        raise ValueError("File CSV cần có cột 'url'.")
    return df.reindex(columns=INPUT_COLUMNS).fillna("")


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """utf-8-sig để Excel trên Windows mở tiếng Việt không bị lỗi font."""
    return df.to_csv(index=False).encode("utf-8-sig")
