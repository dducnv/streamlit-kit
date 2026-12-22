"""Ghi 1 khoá vào config/.env mà AI không cần mở file đó (AI bị chặn đọc config/.env để khoá không lọt vào chat).
Dùng khi người dùng tự dán khoá vào khung chat:

    <python của .venv> scripts/save_key.py TEN_KEY "gia-tri"
    <python của .venv> scripts/save_key.py TEN_KEY < file_chua_khoa   (đọc giá trị từ đầu vào)

Không bao giờ in giá trị khoá ra màn hình.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from config.settings import save_config  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print("Cách dùng: scripts/save_key.py TEN_KEY \"gia-tri\"")
        return 1
    key = sys.argv[1]
    value = sys.argv[2] if len(sys.argv) > 2 else sys.stdin.read()
    if not value.strip():
        print(f"[LỖI] Chưa có giá trị cho {key}")
        return 1
    try:
        save_config({key: value.strip()})
    except (ValueError, OSError) as exc:
        print(f"[LỖI] Không lưu được {key}: {exc}")
        return 1
    print(f"[OK] Đã lưu {key} vào config/.env")
    return 0


if __name__ == "__main__":
    sys.exit(main())
