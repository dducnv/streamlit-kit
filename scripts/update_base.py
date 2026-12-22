"""Liên kết tool với khung gốc và lấy bản cập nhật của khung. AI chạy (người dùng không cần gõ).
Chỉ dùng thư viện chuẩn -> chạy được cả khi chưa có .venv.

    <python> scripts/update_base.py --init    # lần đầu tạo tool: tách khỏi repo khung, giữ remote 'base' để nhận cập nhật
    <python> scripts/update_base.py           # kiểm tra khung có bản mới không
    <python> scripts/update_base.py --apply   # gộp bản mới của khung vào tool

Tool nhận cập nhật từ nhánh "stable" của khung (GitHub tự đưa bản đã qua kiểm tra từ main sang stable).
KHÔNG chạy --init trong chính repo khung (khi đang bảo trì khung).
Mã thoát: 0 = xong / không có gì làm; 2 = cần người dùng quyết (có thay đổi chưa lưu, lịch sử không nối); 3 = xung đột cần xử lý.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = os.getenv("BASE_REPO_URL", "https://github.com/dducnv/streamlit-kit.git")
OLD_BASE_URLS = ("https://github.com/dducnv/streamlit-structure.git",)  # tên cũ của khung
BASE_REMOTE = "base"
BASE_BRANCH = "stable"
TOOL_BRANCH = "main"
BASE_REF = f"{BASE_REMOTE}/{BASE_BRANCH}"
# File chỉ dùng ở repo khung -> xoá khỏi tool (vd Dependabot sẽ mở PR lạ trên repo GitHub riêng của người dùng)
KIT_ONLY_FILES = (
    ".github/dependabot.yml",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "install.sh",
    "install.ps1",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/bao-loi.yml",
    ".github/ISSUE_TEMPLATE/y-tuong.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/workflows/pr-base.yml",
    ".github/social-preview/social-preview.png",
    ".github/social-preview/source.html",
    "evals",  # bộ bài thử đo quy tắc của khung (cả thư mục)
    ".claude-plugin",  # plugin Claude Code để AI tự tìm thấy khung (cả thư mục)
    "plugins",
)
LIBRARY_FILES = ("pyproject.toml", "uv.lock", ".python-version")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def git(*args: str, timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def remote_url(name: str) -> str:
    result = git("remote", "get-url", name)
    return result.stdout.strip() if result.returncode == 0 else ""


def same_repo(a: str, b: str) -> bool:
    def norm(url: str) -> str:  # https://, ssh://, git@host:owner/repo, file:// -> host/owner/repo
        url = url.strip().lower().rstrip("/").removesuffix(".git")
        for prefix in ("https://", "http://", "ssh://", "file://", "git@"):
            url = url.removeprefix(prefix)
        return url.replace(":", "/")
    return norm(a) == norm(b)


def is_base(url: str) -> bool:
    return any(same_repo(url, known) for known in (BASE_URL, *OLD_BASE_URLS))


def fetch() -> bool:
    if remote_url(BASE_REMOTE) != BASE_URL and is_base(remote_url(BASE_REMOTE)):
        git("remote", "set-url", BASE_REMOTE, BASE_URL)  # khung đổi tên -> trỏ về địa chỉ mới
    refspec = f"+refs/heads/{BASE_BRANCH}:refs/remotes/{BASE_REF}"  # tải rõ nhánh, kể cả khi clone chỉ lấy 1 nhánh
    result = git("fetch", "--quiet", BASE_REMOTE, refspec, timeout=120)
    if result.returncode != 0:
        print(f"[BỎ QUA] Không tải được khung gốc (mất mạng?): {result.stderr.strip()[:200]}")
    return result.returncode == 0


def pending() -> list[str]:
    result = git("log", "--oneline", f"HEAD..{BASE_REF}")
    return result.stdout.strip().splitlines() if result.returncode == 0 else []


def identity() -> list[str]:
    if git("config", "user.email").stdout.strip():
        return []
    return ["-c", "user.name=Streamlit Tool", "-c", "user.email=tool@localhost"]


def drop_kit_only_files() -> None:
    # Còn trong Git hoặc còn trên máy (tải bản nén thì file đã bị bỏ sẵn nhưng lịch sử khung vẫn có)
    tracked = git("ls-files", "--", *KIT_ONLY_FILES).stdout.splitlines()
    present = [name for name in KIT_ONLY_FILES
               if (ROOT / name).exists() or any(t == name or t.startswith(name + "/") for t in tracked)]
    if not present:
        return
    git("rm", "-r", "-q", "-f", "--ignore-unmatch", "--", *present)
    git(*identity(), "commit", "-q", "-m", "Bỏ file chỉ dành cho repo khung", "--", *present)
    print(f"[OK] Đã bỏ file chỉ dành cho repo khung: {', '.join(present)}")


def linked_history() -> bool:
    return git("merge-base", "HEAD", BASE_REF).returncode == 0


def init() -> int:
    if not (ROOT / ".git").exists():
        git("init", "--quiet")  # tải bằng ZIP: chưa có Git
    if remote_url(BASE_REMOTE):
        print("[OK] Tool đã liên kết với khung gốc (remote 'base')")
        return 0
    origin = remote_url("origin")
    if origin and is_base(origin):
        git("remote", "rename", "origin", BASE_REMOTE)
        git("branch", "--unset-upstream")
        if git("branch", "--show-current").stdout.strip() != TOOL_BRANCH:
            git("branch", "-M", TOOL_BRANCH)  # clone từ nhánh stable -> đổi tên nhánh của tool thành main
        print("[OK] Đã tách tool khỏi repo khung: 'origin' -> 'base' (chỉ để nhận cập nhật)")
    else:
        git("remote", "add", BASE_REMOTE, BASE_URL)
        print("[OK] Đã thêm remote 'base' trỏ tới khung gốc")
    git("remote", "set-url", "--push", BASE_REMOTE, "KHONG-DUOC-DAY-LEN-KHUNG-GOC")
    if git("rev-parse", "--verify", "--quiet", "HEAD").returncode != 0 and fetch():
        # Repo mới tạo (tải ZIP): lấy lịch sử khung làm gốc, giữ nguyên mọi file đang có
        git("reset", "--quiet", BASE_REF)
        git("branch", "-M", TOOL_BRANCH)
        print("[OK] Đã nối lịch sử với khung gốc; file hiện có giữ nguyên")
    drop_kit_only_files()
    return 0


def check() -> int:
    if not remote_url(BASE_REMOTE):
        print("[BỎ QUA] Chưa liên kết khung gốc (chạy --init khi tạo tool mới)")
        return 0
    if not fetch():
        return 0
    if not linked_history():
        print("[CẬP NHẬT THỦ CÔNG] Lịch sử tool không nối với khung (tool tạo theo cách cũ)"
              " — làm theo skill updating-from-base mục 4")
        return 2
    new = pending()
    if not new:
        print("[OK] Khung đã là bản mới nhất")
        return 0
    print(f"[CÓ CẬP NHẬT] Khung có {len(new)} thay đổi mới:")
    for line in new[:20]:
        print(f"  - {line}")
    return 0


def apply() -> int:
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        print("[DỪNG] Tool có thay đổi chưa lưu (chưa commit). Lưu lại trước rồi chạy lại --apply")
        return 2
    code = check()
    if code or not pending():
        return code
    result = git(*identity(), "merge", "--no-edit", "-m", "Cập nhật khung từ base", BASE_REF, timeout=120)
    if result.returncode != 0:
        conflicts = git("diff", "--name-only", "--diff-filter=U").stdout.split()
        if not conflicts:
            print(f"[LỖI] Không gộp được: {(result.stderr or result.stdout).strip()[:300]}")
            return 3
        print("[XUNG ĐỘT] Cần xử lý các file sau theo skill updating-from-base (huỷ: git merge --abort):")
        for name in conflicts:
            print(f"  - {name}")
        return 3
    changed = git("diff", "--name-only", "ORIG_HEAD", "HEAD").stdout.split()
    print(f"[OK] Đã cập nhật khung ({len(changed)} file đổi):")
    for name in changed:
        print(f"  - {name}")
    drop_kit_only_files()
    subprocess.run([sys.executable, str(ROOT / "scripts" / "bootstrap.py")], cwd=ROOT)
    if any(name in changed for name in LIBRARY_FILES):
        print("[TIẾP] Thư viện / bản Python đã đổi -> chạy: uv sync")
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
        print("[BỎ QUA] Máy chưa có Git -> tool không tự nhận cập nhật khung")
        return 0
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    return {"--init": init, "--apply": apply}.get(arg, check)()


if __name__ == "__main__":
    sys.exit(main())
