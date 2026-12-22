"""Khám sức khoẻ tool ("bác sĩ tool") — skill maintaining-tool. Chỉ xem, KHÔNG sửa gì:

    Windows:  .venv/Scripts/python.exe scripts/doctor.py      macOS:  .venv/bin/python scripts/doctor.py

1. scripts/check.py (cú pháp, quy tắc, mở từng màn hình, script xác thực kết quả).
2. Thư viện có bản mới (uv): trong khoảng phiên bản đang cho phép / bản lớn mới (số đầu tăng).
3. Khung có bản mới (scripts/update_base.py).
4. Tên model AI và địa chỉ API trong code — dịch vụ hay bỏ model cũ, AI đối chiếu tài liệu chính thức.
5. Lần xác thực kết quả gần nhất (data/samples/ket_qua_kiem_tra.json) + nguồn tài liệu quá hạn xem lại (data/sources.json).
Ghi một dòng tóm tắt vào cuối contexts/features/health_log.md (AI đọc ở đầu phiên để biết lần khám gần nhất).
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEALTH_LOG = ROOT / "contexts" / "features" / "health_log.md"
RESULT_FILE = ROOT / "data" / "samples" / "ket_qua_kiem_tra.json"
SOURCES_FILE = ROOT / "data" / "sources.json"
MODEL = re.compile(r"""["']((?:gpt|o\d|chatgpt|claude|gemini|gemma|llama|qwen|mistral|deepseek|grok|sonar)[\w.:/-]*)["']""",
                   re.IGNORECASE)
API_HOST = re.compile(r"https://([a-z0-9.-]+\.[a-z]{2,})(/[\w./-]*)?", re.IGNORECASE)
STALE_DAYS = 90
KIT_CODE = ("src/utils/", "src/auth/")  # code của khung — khung tự bảo trì, không cần tool đối chiếu


def _run(*cmd: str, timeout: int = 900) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError) as exc:
        return subprocess.CompletedProcess(cmd, 1, "", str(exc))


def check_tool() -> tuple[bool, str]:
    result = _run(sys.executable, "scripts/check.py")
    tail = [line for line in result.stdout.splitlines() if line.startswith(("  - ", "[LỖI]", "[CẢNH BÁO]"))]
    return result.returncode == 0, "\n".join(tail[:15])


def libraries() -> tuple[list[str], list[str]]:
    from scripts.uv_lock import find_uv

    uv = find_uv()
    if not uv:
        return [], ["(máy chưa có uv — không xem được thư viện)"]
    dry = _run(uv, "lock", "--upgrade", "--dry-run")
    in_range = [line.strip()[7:] for line in (dry.stdout + dry.stderr).splitlines() if line.strip().startswith("Update ")]
    tree = _run(uv, "tree", "--outdated", "--depth", "1", "--frozen")
    major = []  # bản mới khác số đầu (vd 2.x -> 3.x): thường đổi cách dùng, phải sửa code
    for line in tree.stdout.splitlines():
        found = re.search(r"([\w.-]+) v(\d+)\S* \(latest: v(\d+)", line)
        if found and int(found.group(3)) > int(found.group(2)):
            major.append(re.sub(r"^[├└│─\s]+", "", line))
    return in_range, major


def base_update() -> str:
    result = _run(sys.executable, "scripts/update_base.py", timeout=120)
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    return lines[-1] if lines else "(không kiểm tra được)"


def ai_models_and_apis() -> list[str]:
    found = []
    for path in sorted([ROOT / "app.py", *(ROOT / "src").rglob("*.py"), *(ROOT / "config").glob("*.py")]):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(KIT_CODE):
            continue
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in MODEL.finditer(line):
                found.append(f"{rel}:{no}: model {match.group(1)}")
            for match in API_HOST.finditer(line):
                if not match.group(1).endswith(("fonts.google.com", "github.com")):
                    found.append(f"{rel}:{no}: API {match.group(0)}")
    return found


def last_verification() -> tuple[str, bool]:
    try:
        records = json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "chưa có (scripts/verify_*.py dùng scripts/expect.py)", False
    days = [r.get("checked_on", "") for r in records.values() if r.get("checked_on")]
    oldest = min(days) if days else ""
    stale = not oldest or (date.today() - date.fromisoformat(oldest)).days > STALE_DAYS
    passed = sum(r.get("passed", 0) for r in records.values())
    total = sum(r.get("total", 0) for r in records.values())
    return f"{passed}/{total} đạt, ngày {oldest}", stale


def overdue_sources() -> list[str]:
    try:
        sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    today = date.today().isoformat()
    return [f"{s.get('title', '?')} (hạn {s['review_before']})" for s in sources
            if isinstance(s, dict) and s.get("review_before") and s["review_before"] < today]


def main() -> int:
    print("Đang khám tool (mất 1–3 phút)...\n")
    ok, detail = check_tool()
    in_range, major = libraries()
    base = base_update()
    found = ai_models_and_apis()
    verification, stale = last_verification()

    print(f"[{'OK' if ok else 'LỖI'}] scripts/check.py {'đạt' if ok else 'KHÔNG đạt'}")
    if detail:
        print("      " + detail.replace("\n", "\n      "))
    print(f"[{'CÓ' if in_range else 'OK'}] Thư viện có bản mới trong khoảng cho phép: {len(in_range)}")
    for line in in_range:
        print(f"      {line}")
    print(f"[{'CÓ' if major else 'OK'}] Thư viện có bản lớn mới (số đầu tăng, thường đổi cách dùng): {len(major)}")
    for line in major:
        print(f"      {line}")
    print(f"[--] Khung: {base}")
    print(f"[{'XEM' if found else 'OK'}] Model AI / API trong code (đối chiếu tài liệu chính thức xem còn dùng được không):")
    for line in found or ["      (không có)"]:
        print(f"      {line}")
    print(f"[{'CŨ' if stale else 'OK'}] Xác thực kết quả gần nhất: {verification}")
    overdue = overdue_sources()
    if overdue:
        print(f"[CŨ] Nguồn tài liệu quá hạn xem lại (tra bản mới, hỏi người dùng trước khi đổi số): {len(overdue)}")
        for line in overdue:
            print(f"      {line}")

    summary = (f"- {date.today().isoformat()}: check.py {'đạt' if ok else 'KHÔNG đạt'}; "
               f"{len(in_range)} thư viện có bản mới, {len(major)} bản lớn; {len(found)} model/API cần đối chiếu; "
               f"xác thực {verification}")
    if not HEALTH_LOG.exists():
        HEALTH_LOG.write_text("# NHẬT KÝ KHÁM SỨC KHOẺ TOOL\n\nscripts/doctor.py ghi một dòng mỗi lần khám "
                              "(skill maintaining-tool). Dòng cuối = lần khám gần nhất.\n\n", encoding="utf-8")
    with HEALTH_LOG.open("a", encoding="utf-8") as handle:
        handle.write(summary + "\n")
    print(f"\nĐã ghi vào {HEALTH_LOG.relative_to(ROOT).as_posix()}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
