"""Chạy một việc định kỳ của tool (ĐỀ XUẤT — contexts/rules/automation.md). Lịch hẹn giờ gọi lệnh này:

    Windows:  .venv/Scripts/python.exe scripts/run_job.py <ten>      macOS / máy chủ:  .venv/bin/python scripts/run_job.py <ten>

Việc nằm ở src/jobs/<ten>.py, có hàm run() trả về một câu tóm tắt (không dùng widget Streamlit, gọi service).
Ghi kết quả vào outputs/jobs/<ten>.json (màn hình hiện "lần chạy gần nhất" bằng job_status() trong src/utils/jobs.py)
và outputs/jobs/<ten>.log. Lỗi -> thoát mã 1, và nếu đặt JOB_ALERT thì báo: telegram | webhook | email:<địa chỉ>.
"""
import importlib
import json
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from config.settings import get_config, output_dir  # noqa: E402

LOCK_MAX_AGE = 6 * 3600  # khoá cũ hơn 6 giờ coi như lần chạy trước đã chết giữa chừng


def _alert(name: str, message: str) -> None:
    target = get_config("JOB_ALERT").strip()
    if not target:
        return
    from src.utils import notify

    text = f"[{get_config('APP_TITLE', 'Tool')}] Việc \"{name}\" bị lỗi: {message}"
    try:
        if target == "telegram":
            notify.send_telegram(text)
        elif target == "webhook":
            notify.send_webhook(text)
        elif target.startswith("email:"):
            notify.send_email([target[6:]], text[:120], text)
    except ValueError as exc:
        print(f"[CẢNH BÁO] Không gửi được báo lỗi: {exc}")


def run(name: str) -> int:
    folder = output_dir("jobs")
    lock = folder / f"{name}.lock"
    if lock.exists() and time.time() - lock.stat().st_mtime < LOCK_MAX_AGE:
        print(f"[BỎ QUA] {name} đang chạy ở lần trước")
        return 0
    lock.touch()
    started, ok = time.time(), False
    try:
        message = str(importlib.import_module(f"src.jobs.{name}").run() or "Xong")
        ok = True
    except ValueError as exc:  # lỗi dễ hiểu do service raise
        message = str(exc)
    except Exception:  # noqa: BLE001 — lỗi kỹ thuật: ghi chi tiết vào log, báo ngắn gọn
        message = "Lỗi kỹ thuật, xem outputs/jobs/" + f"{name}.log"
        with (folder / f"{name}.log").open("a", encoding="utf-8") as log:
            log.write(traceback.format_exc())
    finally:
        lock.unlink(missing_ok=True)
    record = {"last_run": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "ok": ok, "message": message[:500],
              "seconds": round(time.time() - started, 1)}
    (folder / f"{name}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    with (folder / f"{name}.log").open("a", encoding="utf-8") as log:
        log.write(f"{record['last_run']} {'OK' if ok else 'LỖI'} {message[:500]}\n")
    print(f"[{'OK' if ok else 'LỖI'}] {name}: {message}")
    if not ok:
        _alert(name, message)
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2 or not (ROOT / "src" / "jobs" / f"{sys.argv[1]}.py").exists():
        jobs = sorted(p.stem for p in (ROOT / "src" / "jobs").glob("*.py") if p.stem != "__init__")
        print("Cách dùng: scripts/run_job.py <ten>. Có: " + (", ".join(jobs) or "(chưa có việc nào trong src/jobs/)"))
        sys.exit(2)
    sys.exit(run(sys.argv[1]))
