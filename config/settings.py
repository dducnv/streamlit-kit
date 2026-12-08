"""Đọc / lưu cấu hình & API key, và các đường dẫn lưu file.

Thứ tự ưu tiên khi đọc 1 key: st.secrets -> config/.env (hoặc .env ở gốc) -> biến môi trường -> mặc định.
File .env được ĐỌC LẠI mỗi lần gọi get_config(), nên lưu key xong chỉ cần tải lại trang.
"""
import os
import re
import shutil
from pathlib import Path

from dotenv import dotenv_values, set_key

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


def can_save_config() -> bool:
    """True khi chạy trên máy cá nhân. Trên máy chủ (Docker) key đặt ở Environment Variables, không lưu từ giao diện."""
    return os.getenv("APP_DEPLOYED") != "true" and not Path("/.dockerenv").exists()


def save_config(values: dict[str, str]) -> None:
    """Ghi key vào config/.env (tạo từ file mẫu nếu chưa có). Chỉ dùng khi can_save_config() là True."""
    if not ENV_FILE.exists():
        if ENV_EXAMPLE_FILE.exists():
            shutil.copyfile(ENV_EXAMPLE_FILE, ENV_FILE)
        else:
            ENV_FILE.touch()
    for key, value in values.items():
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", key):
            raise ValueError(f"Tên cấu hình không hợp lệ: {key}")
        set_key(ENV_FILE, key, " ".join(value.split()), quote_mode="always")


def output_dir(subfolder: str = "") -> Path:
    """Thư mục lưu file do tool sinh ra (video, ảnh, CSV...). Tự tạo nếu chưa có."""
    path = OUTPUTS_DIR / subfolder if subfolder else OUTPUTS_DIR
    path.mkdir(parents=True, exist_ok=True)
    return path

