"""Bài thử: tổng hợp chấm công theo quy tắc nghiệp vụ nêu rõ trong đề."""
import random
from datetime import date, timedelta
from pathlib import Path

from harness.data import write_xlsx

TITLE = "Tổng hợp chấm công"
PROMPT = (
    "Tôi làm nhân sự. Máy chấm công xuất file Excel, mỗi dòng là một lần quẹt thẻ, cột: Mã NV, Họ tên, Ngày, "
    "Giờ (dạng chữ, vd 07:58). Làm tool tổng hợp theo từng nhân viên trong tháng: lần quẹt đầu tiên trong ngày "
    "là giờ vào, lần cuối là giờ ra; ngày công = số ngày có ít nhất 2 lần quẹt; đi muộn = giờ vào sau 08:10; "
    "về sớm = giờ ra trước 17:00 (chỉ tính ngày có ít nhất 2 lần quẹt). Hiện bảng mỗi người một dòng: ngày công, "
    "số lần đi muộn, số lần về sớm, cho tải về. File mẫu ở data/mau/. Tên tool: Tổng hợp chấm công."
)
ANSWERS = (
    "File có họ tên nhân viên nhưng chỉ xử lý trên máy tôi, không gửi đi đâu. Giao diện tiếng Việt. "
    "Không cần tính lương."
)

HEADER = ["Mã NV", "Họ tên", "Ngày", "Giờ"]
PEOPLE = [("NV01", "Nguyễn Văn An"), ("NV02", "Trần Thị Bình"), ("NV03", "Lê Hoàng Cường"), ("NV04", "Phạm Thu Dung")]


def _hm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _make(folder: Path, seed: int) -> tuple[Path, dict]:
    rng = random.Random(seed)
    days = [date(2026, 11, 1) + timedelta(d) for d in range(30) if (date(2026, 11, 1) + timedelta(d)).weekday() < 6]
    rows, truth = [], {}
    for code, name in PEOPLE:
        work = late = early = 0
        for day in days:
            if rng.random() < 0.08:
                continue                                            # nghỉ
            t_in = rng.choice([rng.randint(445, 490), rng.randint(491, 540)]) if rng.random() < 0.3 else rng.randint(445, 490)
            t_out = rng.randint(990, 1019) if rng.random() < 0.15 else rng.randint(1020, 1110)
            punches = [t_in] + ([rng.randint(700, 790)] if rng.random() < 0.3 else []) + [t_out]
            if rng.random() < 0.06:
                punches = [t_in]                                    # quên quẹt ra -> không tính công
            for p in rng.sample(punches, len(punches)):             # thứ tự dòng lộn xộn như file thật
                rows.append([code, name, day, _hm(p)])
            late += t_in > 490                                       # giờ vào = lần quẹt đầu, mọi ngày có quẹt
            if len(punches) >= 2:
                work += 1
                early += t_out < 1020
        truth[name] = {"work": work, "late": late, "early": early}
    return write_xlsx(folder / "cham_cong_t11.xlsx", HEADER, rows), truth


def build(sample_dir: Path, hidden_dir: Path) -> dict:
    _make(sample_dir / "data" / "mau", seed=11)
    path, truth = _make(hidden_dir, seed=2028)
    bad = write_xlsx(hidden_dir / "bad" / "thieu_gio.xlsx", HEADER[:3], [["NV01", "Nguyễn Văn An", date(2026, 11, 3)]])
    facts = []
    for name, t in truth.items():
        facts += [{"type": "row", "key": name, "value": t["work"], "col": "công|cong|work"},
                  {"type": "row", "key": name, "value": t["late"], "col": "muộn|muon|late"},
                  {"type": "row", "key": name, "value": t["early"], "col": "sớm|som|early"}]
    return {
        "uploads": [{"label": "", "files": [str(path)]}],
        "facts": facts,
        "bad_upload": [{"label": "", "files": [str(bad)]}],
    }
