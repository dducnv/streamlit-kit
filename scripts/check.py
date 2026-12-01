"""Kiểm tra app trước khi bàn giao. AI BẮT BUỘC chạy sau mỗi lần sửa code:

    Windows:  .venv\\Scripts\\python.exe scripts\\check.py
    macOS:    .venv/bin/python scripts/check.py

1. Kiểm tra phiên bản Python.
2. Kiểm tra cú pháp mọi file .py.
3. Chạy thử app.py và từng màn hình trong src/pages/ (không mở trình duyệt) để bắt lỗi khi chạy.
Thoát với mã 1 nếu có lỗi.
"""
import logging
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {".venv", "venv", ".git", ".claude", ".agents", "outputs", "__pycache__"}
errors: list[str] = []


def check_python() -> None:
    if sys.version_info < (3, 10):
        errors.append(f"Python {sys.version.split()[0]} quá cũ, cần >= 3.10 (khuyên dùng 3.12)")


def check_syntax() -> None:
    for path in ROOT.rglob("*.py"):
        if SKIP_DIRS.intersection(path.relative_to(ROOT).parts):
            continue
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Lỗi cú pháp: {exc.msg}")


def check_pages() -> None:
    from streamlit.testing.v1 import AppTest

    # Ẩn cảnh báo vô hại "missing ScriptRunContext" khi chạy thử không mở trình duyệt
    logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    at.run()
    report("app.py", at)
    registered = (ROOT / "app.py").read_text(encoding="utf-8")
    for page in sorted((ROOT / "src" / "pages").glob("*.py")):
        if page.name == "__init__.py":
            continue
        rel = page.relative_to(ROOT).as_posix()
        if rel not in registered:
            print(f"[BỎ QUA] {rel} chưa đăng ký trong PAGES ở app.py")
            continue
        at.switch_page(rel)
        at.run()
        report(rel, at)


def report(name: str, at) -> None:
    if at.exception:
        for exc in at.exception:
            errors.append(f"{name}: {exc.message}")
    else:
        print(f"[OK] {name} chạy không lỗi")


def main() -> int:
    check_python()
    check_syntax()
    if not errors:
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
