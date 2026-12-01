"""Đọc cấu hình & API key, và các đường dẫn lưu file.

Thứ tự ưu tiên khi đọc 1 key: st.secrets -> config/.env (hoặc .env ở gốc) -> biến môi trường -> mặc định.
File .env được ĐỌC LẠI mỗi lần gọi get_config(), nên người dùng sửa .env xong chỉ cần tải lại trang.
"""
import os
from pathlib import Path

from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"
ENV_FILE = BASE_DIR / "config" / ".env"
ENV_EXAMPLE_FILE = BASE_DIR / "config" / ".env.example"
_ENV_FILES = (ENV_FILE, BASE_DIR / ".env")


def _read_env_file() -> dict[str, str]:
    for path in _ENV_FILES:
        if path.exists():
            return {k: v for k, v in dotenv_values(path).items() if v}
    return {}


def get_config(key: str, default: str = "") -> str:
    """Đọc 1 biến cấu hình. Không bao giờ hardcode key trong code — luôn gọi hàm này."""
    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass  # Chưa có secrets.toml hoặc chạy ngoài Streamlit -> đọc từ .env
    return _read_env_file().get(key) or os.getenv(key) or default


def output_dir(subfolder: str = "") -> Path:
    """Thư mục lưu file do tool sinh ra (video, ảnh, CSV...). Tự tạo nếu chưa có."""
    path = OUTPUTS_DIR / subfolder if subfolder else OUTPUTS_DIR
    path.mkdir(parents=True, exist_ok=True)
    return path

