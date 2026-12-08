"""Chuẩn bị máy sau khi cài thư viện. run.bat / run.sh tự gọi; AI cũng có thể chạy tay:

    Windows:  .venv/Scripts/python.exe scripts/bootstrap.py   (cmd: dùng dấu \\)
    macOS:    .venv/bin/python scripts/bootstrap.py

Việc làm (an toàn khi chạy lại nhiều lần):
1. Tạo config/.env từ config/.env.example; nếu đã có thì THÊM các key mới (có trong file mẫu mà .env chưa có).
2. Tạo thư mục outputs/.
3. Chép skill "developing-with-streamlit" (đi kèm thư viện Streamlit) vào .claude/skills và .agents/skills
   để AI (Claude Code, Cursor, Codex...) đọc được. Chép thật, không dùng symlink -> chạy được trên Windows.
   Skill riêng của khung nằm ở .agents/skills/<ten>/ (lên Git) và được chép sang .claude/skills/ cho Claude Code.
4. Tạo ~/.streamlit/credentials.toml rỗng để Streamlit không dừng lại hỏi email ở lần chạy đầu.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "developing-with-streamlit"
ENV_FILE = ROOT / "config" / ".env"
ENV_EXAMPLE = ROOT / "config" / ".env.example"
KEY_LINE = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=")  # dòng KEY=... (không tính dòng bắt đầu bằng #)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _keys_in(lines: list[str]) -> set[str]:
    keys = set()
    for line in lines:
        match = re.match(r"^\s*#?\s*([A-Z][A-Z0-9_]*)\s*=", line)
        if match:
            keys.add(match.group(1))
    return keys


def sync_env_file() -> None:
    """Tạo config/.env, hoặc bổ sung key mới từ .env.example (không đụng giá trị đã điền)."""
    if not ENV_EXAMPLE.exists():
        return
    if not ENV_FILE.exists():
        shutil.copyfile(ENV_EXAMPLE, ENV_FILE)
        print("[OK] Đã tạo config/.env từ file mẫu")
        return
    existing = _keys_in(ENV_FILE.read_text(encoding="utf-8").splitlines())
    new_lines = [
        line for line in ENV_EXAMPLE.read_text(encoding="utf-8").splitlines()
        if KEY_LINE.match(line) and KEY_LINE.match(line).group(1) not in existing
    ]
    if new_lines:
        with ENV_FILE.open("a", encoding="utf-8") as f:
            f.write("\n# --- Key mới thêm tự động từ .env.example ---\n" + "\n".join(new_lines) + "\n")
        names = ", ".join(KEY_LINE.match(line).group(1) for line in new_lines)
        print(f"[OK] Đã thêm vào config/.env: {names}")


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


def sync_project_skills() -> None:
    """Chép skill riêng của khung (.agents/skills/<ten>/) sang .claude/skills/ để Claude Code nạp được."""
    source_root = ROOT / ".agents" / "skills"
    if not source_root.exists():
        return
    for source in sorted(source_root.iterdir()):
        if source.name == SKILL_NAME or not (source / "SKILL.md").exists():
            continue
        target = ROOT / ".claude" / "skills" / source.name
        if target.is_symlink() or target.is_file():
            target.unlink()
        elif target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))


def ensure_streamlit_credentials() -> None:
    cred = Path.home() / ".streamlit" / "credentials.toml"
    if not cred.exists():
        cred.parent.mkdir(parents=True, exist_ok=True)
        cred.write_text('[general]\nemail = ""\n', encoding="utf-8")


def main() -> None:
    steps = (sync_env_file, ensure_outputs_dir, copy_streamlit_skill, sync_project_skills, ensure_streamlit_credentials)
    for step in steps:
        try:
            step()
        except Exception as exc:  # một bước lỗi không được chặn việc mở app
            print(f"[CẢNH BÁO] {step.__name__}: {exc}")
    print("[OK] Môi trường đã sẵn sàng")


if __name__ == "__main__":
    main()
