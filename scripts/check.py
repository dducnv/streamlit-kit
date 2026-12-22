"""Kiểm tra tool trước khi bàn giao. AI BẮT BUỘC chạy sau mỗi lần sửa code:

    Windows:  .venv/Scripts/python.exe scripts/check.py   (cmd: dùng dấu \\)
    macOS:    .venv/bin/python scripts/check.py

1. Kiểm tra cú pháp mọi file .py.
2. Mở thử app.py và TỪNG màn hình trong src/pages/ (không mở trình duyệt).
   Key trong config/.env.example chưa điền sẽ được gán giá trị giả, để chạy qua đoạn "thiếu key -> st.stop()".
   Chỉ MỞ màn hình, không bấm nút — luồng chính cần tự chạy thử thêm.
3. Soát quy tắc trong app.py, config/, src/: LỖI khi tắt SSL, dùng use_container_width, viết key thẳng
   trong code, gọi requests không có timeout, file_uploader không giới hạn type; CẢNH BÁO khi file quá
   ~150 dòng, có emoji, gọi st.title() thay page_header(), hiện nguyên văn lỗi gốc cho người dùng
   (luật đọc cấu trúc code nằm ở scripts/code_rules.py).
4. Thư viện & Python (scripts/uv_lock.py): uv.lock khớp pyproject.toml, requirements.txt khớp uv.lock
   (trên máy: tự sửa; trên GitHub: báo lỗi), Dockerfile dùng cùng bản Python với .python-version.
5. Tool đã bật đăng nhập (app.py gọi require_login()): mở thử màn hình đăng nhập + màn hình "Người dùng".
6. Chạy các script xác thực của tool: scripts/verify_*.py (lỗi nếu script thoát mã khác 0); có code trong
   src/services/ mà chưa có script nào -> CẢNH BÁO (skill verifying-tool-results).
Thoát với mã 1 nếu có lỗi (cảnh báo không làm hỏng kết quả).
"""
import ast
import logging
import os
import py_compile
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {".venv", "venv", ".git", ".claude", ".agents", "outputs", "__pycache__"}
errors: list[str] = []
warnings: list[str] = []

LINT_TARGETS = ("app.py", "config", "src")
MAX_LINES = 150
FORBIDDEN = [
    (re.compile(r"verify\s*=\s*False"), "tắt kiểm tra SSL (verify=False) — xem environment_setup.md"),
    (re.compile(r"use_container_width"), 'dùng use_container_width (đã bỏ) — thay bằng width="stretch"'),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|xox[abp]-[A-Za-z0-9-]{10,}"),
     "có chuỗi giống API key viết thẳng trong code — đọc bằng get_config()"),
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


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


def _lint_files():
    for target in LINT_TARGETS:
        path = ROOT / target
        if path.is_file():
            yield path
        elif path.is_dir():
            yield from (p for p in sorted(path.rglob("*.py")) if "__pycache__" not in p.parts)


def check_rules() -> None:
    from scripts.code_rules import check_tree

    for path in _lint_files():
        name = path.relative_to(ROOT).as_posix()
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        for no, line in enumerate(lines, 1):
            for pattern, message in FORBIDDEN:
                if pattern.search(line):
                    errors.append(f"{name}:{no}: {message}")
            if EMOJI.search(line):
                warnings.append(f"{name}:{no}: có emoji — dùng icon :material/ten_icon:")
        for level, no, message in check_tree(ast.parse(source), name):
            (errors if level == "error" else warnings).append(f"{name}:{no}: {message}")
        if len(lines) > MAX_LINES:
            warnings.append(f"{name}: dài {len(lines)} dòng (nên dưới ~{MAX_LINES}) — tách sang components/ hoặc services/")


def check_auth_pages() -> None:
    """Đăng nhập bật (APP_AUTH=password): màn hình đăng nhập và màn hình quản trị phải mở được."""
    import tempfile

    import config.settings as settings
    from streamlit.testing.v1 import AppTest

    saved = settings._ENV_FILES, settings.OUTPUTS_DIR, {k: os.environ.get(k) for k in ("APP_AUTH", "APP_ADMIN_PASSWORD")}
    with tempfile.TemporaryDirectory() as temp:
        settings._ENV_FILES, settings.OUTPUTS_DIR = (), Path(temp)  # không đụng config/.env và outputs/ thật
        os.environ.update(APP_AUTH="password", APP_ADMIN_PASSWORD="check-dummy-value")
        try:
            at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
            at.run()
            problems = [f"màn hình đăng nhập: {e.message}" for e in at.exception]
            if not at.exception and not at.form_submit_button:
                problems.append("APP_AUTH=password nhưng không hiện ô đăng nhập (app.py cần gọi require_login())")
            at.session_state["auth_user"] = {"name": "admin", "role": "admin"}
            at.run()
            at.switch_page("src/auth/admin_page.py")
            at.run()
            problems += [f"src/auth/admin_page.py: {e.message}" for e in at.exception]
        except Exception as exc:  # noqa: BLE001
            problems = [f"đăng nhập: {exc}"]
        finally:
            settings._ENV_FILES, settings.OUTPUTS_DIR = saved[0], saved[1]
            for key, value in saved[2].items():
                os.environ.pop(key, None) if value is None else os.environ.__setitem__(key, value)
    errors.extend(problems)
    if not problems:
        print("[OK] Đăng nhập + màn hình Người dùng chạy không lỗi")


def check_jobs() -> None:
    """Việc định kỳ src/jobs/<ten>.py phải có hàm run() để scripts/run_job.py gọi được."""
    for path in sorted((ROOT / "src" / "jobs").glob("*.py")):
        if path.name == "__init__.py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        if not any(isinstance(node, ast.FunctionDef) and node.name == "run" for node in tree.body):
            errors.append(f"src/jobs/{path.name}: thiếu hàm run() (scripts/run_job.py gọi hàm này)")


def run_verify_scripts() -> None:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    services = [p for p in (ROOT / "src" / "services").glob("*.py") if p.name != "__init__.py"]
    if services and not list((ROOT / "scripts").glob("verify_*.py")):
        warnings.append("src/services/ đã có code nhưng chưa có scripts/verify_*.py — kiểm tra kết quả với dữ liệu "
                        "mẫu theo skill verifying-tool-results (người dùng sẽ thấy \"đã kiểm tra\" trên tool)")
    for script in sorted((ROOT / "scripts").glob("verify_*.py")):
        name = script.relative_to(ROOT).as_posix()
        result = subprocess.run([sys.executable, str(script)], cwd=ROOT, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", env=env, timeout=600)
        if result.returncode == 0:
            print(f"[OK] {name} đạt")
        else:
            tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
            errors.append(f"{name}: KHÔNG ĐẠT\n      " + "\n      ".join(tail))


def check_kit_only_files() -> None:
    """File chỉ dùng ở repo khung phải có export-ignore, để bản nén tải về không kèm chúng."""
    from scripts.update_base import KIT_ONLY_FILES

    attributes = ROOT / ".gitattributes"
    text = attributes.read_text(encoding="utf-8") if attributes.exists() else ""
    ignored = {line.split()[0] for line in text.splitlines() if line.strip().endswith("export-ignore")}
    missing = [name for name in KIT_ONLY_FILES if name not in ignored]
    if missing:
        errors.append(".gitattributes thiếu 'export-ignore' cho: " + ", ".join(missing))


def check_dependencies() -> None:
    from scripts.uv_lock import check_lock, check_python_version

    lock_errors, lock_warnings = check_lock(strict=os.getenv("CI") == "true")
    errors.extend(lock_errors + check_python_version())
    warnings.extend(lock_warnings)


def main() -> int:
    if sys.version_info < (3, 11):
        errors.append("Python quá cũ, cần >= 3.11 (khuyên dùng 3.12)")
    check_syntax()
    if not errors:
        check_rules()
        check_dependencies()
        check_kit_only_files()
        use_dummy_keys()
        check_pages()
        check_jobs()
        if "require_login(" in (ROOT / "app.py").read_text(encoding="utf-8"):  # tool đã bật đăng nhập
            check_auth_pages()
        run_verify_scripts()
    if warnings:
        print("\n[CẢNH BÁO] Nên sửa:")
        for w in warnings:
            print(f"  - {w}")
    if errors:
        print("\n[LỖI] Cần sửa trước khi bàn giao:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\n[OK] Tất cả kiểm tra đều đạt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
