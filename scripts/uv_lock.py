"""Giữ thư viện và bản Python của tool khớp nhau. scripts/check.py gọi; các script khác dùng find_uv().

- pyproject.toml  : danh sách thư viện + khoảng phiên bản (AI sửa bằng `uv add` / `uv remove`)
- uv.lock         : phiên bản chính xác đã khoá (uv tự sinh) -> máy nào cài cũng ra cùng một bộ thư viện
- requirements.txt: TỰ SINH từ uv.lock, cho Dockerfile và cho run.bat / run.sh khi máy không có uv
- .python-version : bản Python của tool (khung quản lý); dòng FROM trong Dockerfile phải cùng bản

Trên máy: uv.lock / requirements.txt lệch thì tự sửa và báo. Trên GitHub (biến CI=true): không sửa;
uv.lock lệch là LỖI; requirements.txt lệch chỉ CẢNH BÁO (PR của Dependabot chỉ sửa uv.lock) — bước phát hành
trong .github/workflows/check.yml tự tạo lại bằng: python scripts/uv_lock.py --write-requirements
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = ROOT / "requirements.txt"
HEADER = (
    "# TỰ SINH từ uv.lock bởi scripts/check.py — KHÔNG sửa tay.\n"
    "# Thêm thư viện: uv add \"ten-thu-vien\" (AGENTS.md mục 2). File này dùng cho Dockerfile\n"
    "# và cho run.bat / run.sh khi máy không có uv.\n"
)


def find_uv() -> str:
    """Đường dẫn tới uv: trên PATH, hoặc chỗ run.bat / run.sh cài (~/.local/bin, không sửa PATH)."""
    found = shutil.which("uv")
    if found:
        return found
    for name in ("uv.exe", "uv"):
        candidate = Path.home() / ".local" / "bin" / name
        if candidate.is_file():
            return str(candidate)
    return ""


def _run(uv: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([uv, *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)


def exported_requirements(uv: str) -> str | None:
    result = _run(uv, "export", "--format", "requirements.txt", "--frozen", "--quiet",
                  "--no-hashes", "--no-dev", "--no-emit-project", "--no-header")
    return HEADER + result.stdout if result.returncode == 0 else None


def check_lock(strict: bool) -> tuple[list[str], list[str]]:
    """Trả về (lỗi, cảnh báo). strict=True: chỉ kiểm tra, không sửa file."""
    errors: list[str] = []
    warnings: list[str] = []
    uv = find_uv()
    if not uv:
        warnings.append("máy chưa có uv — không kiểm tra được uv.lock / requirements.txt (chạy run.bat / run.sh một lần để cài)")
        return errors, warnings

    lock = _run(uv, "lock", "--check")
    if lock.returncode != 0:
        if "needs to be updated" not in lock.stderr:
            warnings.append(f"không kiểm tra được uv.lock (mất mạng?): {lock.stderr.strip()[:200]}")
            return errors, warnings
        if strict:
            errors.append("uv.lock chưa khớp pyproject.toml — chạy `uv lock` rồi lưu lại")
            return errors, warnings
        fixed = _run(uv, "lock")
        if fixed.returncode != 0:
            errors.append(f"không cập nhật được uv.lock: {fixed.stderr.strip()[:300]}")
            return errors, warnings
        warnings.append("[ĐÃ SỬA] uv.lock chưa khớp pyproject.toml -> đã chạy `uv lock` (nhớ `uv sync` nếu chưa cài)")

    wanted = exported_requirements(uv)
    current = REQUIREMENTS.read_text(encoding="utf-8") if REQUIREMENTS.exists() else ""
    if wanted is None:
        warnings.append("không xuất được requirements.txt từ uv.lock")
    elif wanted != current:
        if strict:
            warnings.append("requirements.txt chưa khớp uv.lock — bước phát hành sẽ tự tạo lại")
        else:
            REQUIREMENTS.write_text(wanted, encoding="utf-8", newline="\n")
            warnings.append("[ĐÃ SỬA] requirements.txt đã được tạo lại từ uv.lock")
    return errors, warnings


def check_python_version() -> list[str]:
    """Dockerfile phải dùng cùng bản Python với .python-version (vd 3.15 <-> FROM python:3.15-slim)."""
    version_file, dockerfile = ROOT / ".python-version", ROOT / "Dockerfile"
    if not version_file.exists() or not dockerfile.exists():
        return []
    wanted = ".".join(version_file.read_text(encoding="utf-8").strip().split(".")[:2])
    match = re.search(r"^FROM\s+python:(\d+\.\d+)", dockerfile.read_text(encoding="utf-8"), re.MULTILINE)
    if match and match.group(1) != wanted:
        return [f"Dockerfile dùng python:{match.group(1)} nhưng .python-version là {wanted} — sửa dòng FROM cho cùng bản"]
    return []


def write_requirements() -> int:
    uv = find_uv()
    content = exported_requirements(uv) if uv else None
    if content is None:
        print("[LỖI] Không xuất được requirements.txt (thiếu uv hoặc uv.lock hỏng)")
        return 1
    REQUIREMENTS.write_text(content, encoding="utf-8", newline="\n")
    print("[OK] Đã tạo lại requirements.txt từ uv.lock")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--write-requirements"]:
        sys.exit(write_requirements())
    print("Cách dùng: python scripts/uv_lock.py --write-requirements")
    sys.exit(1)
