"""Kiểm tra tool trước khi bàn giao. AI BẮT BUỘC chạy sau mỗi lần sửa code:

    Windows:  .venv/Scripts/python.exe scripts/check.py   (cmd: dùng dấu \\)
    macOS:    .venv/bin/python scripts/check.py

1. Kiểm tra cú pháp mọi file .py.
2. Mở thử app.py và TỪNG màn hình trong src/pages/ (không mở trình duyệt).
   Key trong config/.env.example chưa điền sẽ được gán giá trị giả, để chạy qua đoạn "thiếu key -> st.stop()".
   Chỉ MỞ màn hình, không bấm nút — luồng chính cần tự chạy thử thêm.
Thoát với mã 1 nếu có lỗi.
"""
import logging
import os
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {".venv", "venv", ".git", ".claude", ".agents", "outputs", "__pycache__"}
errors: list[str] = []


def check_syntax() -> None:
    for path in ROOT.rglob("*.py"):
        if SKIP_DIRS.intersection(path.relative_to(ROOT).parts):
            continue
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Lỗi cú pháp: {exc.msg}")


def use_dummy_keys() -> None:
    from config.settings import ENV_EXAMPLE_FILE, get_config
    from scripts.bootstrap import KEY_LINE, sync_env_file

    sync_env_file()
    for line in ENV_EXAMPLE_FILE.read_text(encoding="utf-8").splitlines():
        match = KEY_LINE.match(line)
        if match and not get_config(match.group(1)):
            os.environ[match.group(1)] = "check-dummy-value"


def check_pages() -> None:
    from streamlit.testing.v1 import AppTest

    # Ẩn cảnh báo vô hại "missing ScriptRunContext" khi chạy thử không mở trình duyệt
    logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)
    app = str(ROOT / "app.py")
    pages = [p for p in sorted((ROOT / "src" / "pages").rglob("*.py")) if p.name != "__init__.py"]
    for page in [None, *pages]:
        name = "app.py" if page is None else page.relative_to(ROOT).as_posix()
        at = AppTest.from_file(app, default_timeout=60)
        at.run()
        if page is not None:
            try:
                at.switch_page(name)
                at.run()
            except Exception:
                errors.append(f"{name}: chưa đăng ký trong PAGES ở app.py")
                continue
        for exc in at.exception:
            if f"{name}: {exc.message}" not in errors:
                errors.append(f"{name}: {exc.message}")
        if not at.exception:
            print(f"[OK] {name} chạy không lỗi")


def main() -> int:
    if sys.version_info < (3, 10):
        errors.append("Python quá cũ, cần >= 3.10 (khuyên dùng 3.12)")
    check_syntax()
    if not errors:
        use_dummy_keys()
        check_pages()
    if errors:
        print("\n[LỖI] Cần sửa trước khi bàn giao:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\n[OK] Tất cả kiểm tra đều đạt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
