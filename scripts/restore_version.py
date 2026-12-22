"""Đưa tool về một bản đã lưu trước đó. AI chạy (người dùng không cần gõ). Chỉ dùng thư viện chuẩn.

    <python> scripts/restore_version.py           # liệt kê các bản đã lưu gần đây (mã, ngày, tên)
    <python> scripts/restore_version.py <mã>      # đưa tool về bản đó

Cách làm an toàn — không xoá lịch sử, quay lại lần nữa được:
1. Có thay đổi chưa lưu -> tự lưu thành 1 bản ("Lưu trước khi quay lại bản cũ").
2. Chỉ đưa PHẦN CỦA TOOL về bản cũ (app.py, src/, data/, thư viện trong pyproject.toml / uv.lock, ...). Quy tắc, script, skill
   của khung giữ bản hiện tại — nếu không, lần cập nhật khung sau sẽ tưởng đã mới nhất mà file thì cũ.
3. Lưu kết quả thành 1 bản mới ("Quay lại bản ...").
Mã thoát: 0 = xong / không có gì đổi; 1 = lỗi.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL_FILES = {"app.py", "pyproject.toml", "uv.lock", "requirements.txt", "config/.env.example"}
TOOL_DIRS = ("src/", "data/", "contexts/features/", ".streamlit/")
KIT_FILES_IN_TOOL_DIRS = {"src/utils/ui.py"}  # nằm trong src/ nhưng thuộc khung
VERIFY_SCRIPT = re.compile(r"^scripts/verify_[^/]*\.py$")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)


def identity() -> list[str]:
    if git("config", "user.email").stdout.strip():
        return []
    return ["-c", "user.name=Streamlit Tool", "-c", "user.email=tool@localhost"]


def is_tool_file(path: str) -> bool:
    if path in KIT_FILES_IN_TOOL_DIRS:
        return False
    return path in TOOL_FILES or path.startswith(TOOL_DIRS) or bool(VERIFY_SCRIPT.match(path))


def tool_files(ref: str) -> set[str]:
    names = git("ls-tree", "-r", "--name-only", ref).stdout.splitlines()
    return {name for name in names if is_tool_file(name)}


def list_versions() -> int:
    result = git("log", "-20", "--date=format:%Y-%m-%d %H:%M", "--format=%h|%ad|%s")
    if result.returncode != 0:
        print("[LỖI] Chưa có bản nào được lưu (thư mục chưa có Git hoặc chưa commit lần nào)")
        return 1
    print("Các bản đã lưu (mới nhất ở trên) — mã | ngày giờ | tên:")
    for line in result.stdout.splitlines():
        print("  " + line.replace("|", "  |  "))
    return 0


def restore(ref: str) -> int:
    commit = git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").stdout.strip()
    if not commit:
        print(f"[LỖI] Không tìm thấy bản có mã '{ref}'. Chạy không kèm mã để xem danh sách.")
        return 1
    label = git("log", "-1", "--date=format:%Y-%m-%d %H:%M", "--format=%ad: %s", commit).stdout.strip()

    if git("status", "--porcelain").stdout.strip():
        git("add", "-A")
        saved = git(*identity(), "commit", "-q", "-m", "Lưu trước khi quay lại bản cũ")
        if saved.returncode != 0:
            print(f"[LỖI] Không lưu được thay đổi hiện tại: {(saved.stderr or saved.stdout).strip()[:300]}")
            return 1
        print("[OK] Đã lưu các thay đổi chưa lưu thành 1 bản (có thể quay lại bản này sau)")

    old, current = tool_files(commit), tool_files("HEAD")
    to_restore, to_remove = sorted(old), sorted(current - old)
    for i in range(0, len(to_restore), 100):  # chia nhỏ để không vượt giới hạn độ dài lệnh trên Windows
        git("checkout", commit, "--", *to_restore[i:i + 100])
    for i in range(0, len(to_remove), 100):
        git("rm", "-q", "--", *to_remove[i:i + 100])

    changed = git("diff", "--cached", "--name-only").stdout.split()
    if not changed:
        print(f"[OK] Phần của tool ở bản '{label}' giống hệt bản hiện tại — không có gì để đổi")
        return 0
    result = git(*identity(), "commit", "-q", "-m", f"Quay lại bản {label}")
    if result.returncode != 0:
        print(f"[LỖI] Không lưu được bản quay lại: {(result.stderr or result.stdout).strip()[:300]}")
        return 1
    print(f"[OK] Đã đưa tool về bản {label} ({len(changed)} file đổi):")
    for name in changed:
        print(f"  - {name}")
    if "pyproject.toml" in changed or "uv.lock" in changed:
        print("[TIẾP] Thư viện đã đổi -> chạy: uv sync")
    print("[TIẾP] Chạy scripts/check.py để kiểm tra lại tool")
    return 0


def has_git() -> bool:
    """Máy có Git chạy được (không có lệnh git -> FileNotFoundError, macOS chưa cài -> mã lỗi)."""
    try:
        return subprocess.run(["git", "--version"], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def main() -> int:
    if not has_git():
        print("[LỖI] Máy chưa có Git -> không có bản cũ để quay lại")
        return 1
    return restore(sys.argv[1]) if len(sys.argv) > 1 else list_versions()


if __name__ == "__main__":
    sys.exit(main())
