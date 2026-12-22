"""Tài khoản người dùng khi bật đăng nhập (APP_AUTH=password). Không dùng widget ở đây.

- Quản trị viên đầu tiên: APP_ADMIN_USER (mặc định "admin") + APP_ADMIN_PASSWORD trong cấu hình (trên máy chủ:
  Environment Variables). Tài khoản này không nằm trong file nên không bị khoá / xoá nhầm.
- Người dùng khác do quản trị viên tạo trên màn hình "Người dùng": outputs/dang_nhap/users.json
  (trên máy chủ nằm trong Persistent Storage). Mật khẩu chỉ lưu dạng băm (PBKDF2), không lưu mật khẩu thật.
"""
import hashlib
import hmac
import json
import os
import secrets
import threading
from datetime import datetime

from config.settings import get_config, output_dir
from src.auth.texts import TEXTS
from src.utils.ui import text

ROLES = ("user", "admin")
MIN_PASSWORD = 8
_ITERATIONS = 310_000
_LOCK = threading.Lock()


def _file():
    return output_dir("dang_nhap") / "users.json"


def admin_name() -> str:
    return (get_config("APP_ADMIN_USER", "admin") or "admin").strip().casefold()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return f"pbkdf2_sha256${_ITERATIONS}${salt.hex()}${digest.hex()}"


def _matches(password: str, stored: str) -> bool:
    try:
        _, iterations, salt, digest = stored.split("$")
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations))
    except ValueError:
        return False
    return hmac.compare_digest(check.hex(), digest)


def load_users() -> dict[str, dict]:
    try:
        return json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save(users: dict[str, dict]) -> None:
    path = _file()
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temp, path)  # ghi file tạm rồi đổi tên: không bao giờ để lại file hỏng giữa chừng


def authenticate(name: str, password: str) -> dict | None:
    """Đúng tên + mật khẩu và tài khoản đang mở -> {"name", "role"}; sai -> None."""
    name = name.strip().casefold()
    admin_password = get_config("APP_ADMIN_PASSWORD")
    if name == admin_name() and admin_password:
        same = hmac.compare_digest(password.encode(), admin_password.encode())
        return {"name": name, "role": "admin"} if same else None
    user = load_users().get(name)
    if user and user.get("active", True) and _matches(password, user.get("password", "")):
        return {"name": name, "role": user.get("role", "user")}
    return None


def _validate(name: str, password: str | None) -> str:
    name = name.strip().casefold()
    if not name or len(name) > 50:
        raise ValueError(text("err_name", TEXTS))
    if name == admin_name():
        raise ValueError(text("err_reserved", TEXTS))
    if password is not None and len(password) < MIN_PASSWORD:
        raise ValueError(text("err_short", TEXTS, n=str(MIN_PASSWORD)))
    return name


def add_user(name: str, password: str, role: str = "user") -> None:
    name = _validate(name, password)
    with _LOCK:
        users = load_users()
        if name in users:
            raise ValueError(text("err_exists", TEXTS))
        users[name] = {"password": hash_password(password), "role": role if role in ROLES else "user",
                       "active": True, "created": datetime.now().strftime("%Y-%m-%d %H:%M")}
        _save(users)


def update_user(name: str, *, password: str | None = None, role: str | None = None,
                active: bool | None = None) -> None:
    name = _validate(name, password)
    with _LOCK:
        users = load_users()
        if name not in users:
            raise ValueError(text("err_missing", TEXTS))
        if password is not None:
            users[name]["password"] = hash_password(password)
        if role in ROLES:
            users[name]["role"] = role
        if active is not None:
            users[name]["active"] = active
        _save(users)


def delete_user(name: str) -> None:
    with _LOCK:
        users = load_users()
        users.pop(name.strip().casefold(), None)
        _save(users)
