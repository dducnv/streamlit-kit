"""Đọc cấu hình & API key. Thứ tự ưu tiên: st.secrets -> config/.env -> .env ở gốc -> giá trị mặc định."""
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"

for _env in (BASE_DIR / "config" / ".env", BASE_DIR / ".env"):
    if _env.exists():
        load_dotenv(dotenv_path=_env)
        break


def get_config(key: str, default: str = "") -> str:
    """Đọc 1 biến cấu hình. Không bao giờ hardcode key trong code — luôn gọi hàm này."""
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass  # Chưa có secrets.toml -> đọc từ .env
    return os.getenv(key, default)


def output_dir(subfolder: str = "") -> Path:
    """Thư mục lưu file do tool sinh ra (video, ảnh, CSV...). Tự tạo nếu chưa có."""
    path = OUTPUTS_DIR / subfolder if subfolder else OUTPUTS_DIR
    path.mkdir(parents=True, exist_ok=True)
    return path


APP_TITLE = get_config("APP_TITLE", "Marketing Tool")
APP_ICON = get_config("APP_ICON", ":material/apps:")
ENVIRONMENT = get_config("ENVIRONMENT", "development")
DEBUG_MODE = get_config("DEBUG_MODE", "false").lower() in ("true", "1", "yes")
