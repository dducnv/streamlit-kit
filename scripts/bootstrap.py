"""Chuẩn bị máy sau khi cài thư viện. run.bat / run.sh tự gọi; AI cũng có thể chạy tay:

    Windows:  .venv\\Scripts\\python.exe scripts\\bootstrap.py
    macOS:    .venv/bin/python scripts/bootstrap.py

Việc làm (an toàn khi chạy lại nhiều lần):
1. Tạo config/.env từ config/.env.example nếu chưa có.
2. Tạo thư mục outputs/.
3. Chép skill "developing-with-streamlit" (đi kèm thư viện Streamlit) vào .claude/skills và .agents/skills
   để AI (Claude Code, Cursor, Codex...) đọc được. Chép thật, không dùng symlink -> chạy được trên Windows.
4. Tạo ~/.streamlit/credentials.toml rỗng để Streamlit không dừng lại hỏi email ở lần chạy đầu.
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "developing-with-streamlit"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def ensure_env_file() -> None:
    env, example = ROOT / "config" / ".env", ROOT / "config" / ".env.example"
    if not env.exists() and example.exists():
        shutil.copyfile(example, env)
        print("[OK] Đã tạo config/.env từ file mẫu")


def ensure_outputs_dir() -> None:
    (ROOT / "outputs").mkdir(exist_ok=True)


def copy_streamlit_skill() -> None:
    try:
        import streamlit
    except ImportError:
        print("[CẢNH BÁO] Chưa cài streamlit -> bỏ qua bước chép skill")
        return
    source = Path(streamlit.__file__).parent / ".agents" / "skills" / SKILL_NAME
    if not source.exists():
        print(f"[CẢNH BÁO] Streamlit {streamlit.__version__} không có sẵn skill (cần bản >= 1.60)")
        return
    version_tag = f"streamlit=={streamlit.__version__}"
    for target_root in (ROOT / ".claude" / "skills", ROOT / ".agents" / "skills"):
        target = target_root / SKILL_NAME
        marker = target / ".source_version"
        if marker.exists() and marker.read_text().strip() == version_tag:
            continue
        if target.is_symlink() or target.is_file():
            target.unlink()
        elif target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
        marker.write_text(version_tag)
        print(f"[OK] Đã chép skill {SKILL_NAME} vào {target.relative_to(ROOT)}")


def ensure_streamlit_credentials() -> None:
    cred = Path.home() / ".streamlit" / "credentials.toml"
    if not cred.exists():
        cred.parent.mkdir(parents=True, exist_ok=True)
        cred.write_text('[general]\nemail = ""\n', encoding="utf-8")


def main() -> None:
    for step in (ensure_env_file, ensure_outputs_dir, copy_streamlit_skill, ensure_streamlit_credentials):
        try:
            step()
        except Exception as exc:  # một bước lỗi không được chặn việc mở app
            print(f"[CẢNH BÁO] {step.__name__}: {exc}")
    print("[OK] Môi trường đã sẵn sàng")


if __name__ == "__main__":
    main()
