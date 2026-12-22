"""Bài thử: gộp nhiều file Excel bán hàng, tính doanh thu theo cửa hàng."""
import random
from datetime import date
from pathlib import Path

from harness.data import write_xlsx

TITLE = "Gộp doanh thu nhiều file Excel"
PROMPT = (
    "Tôi là kế toán của một chuỗi cửa hàng. Mỗi tháng các cửa hàng gửi tôi file Excel bán hàng, "
    "cùng mẫu cột: Ngày, Cửa hàng, Sản phẩm, Số lượng, Đơn giá. Làm giúp tôi tool: tải lên nhiều file "
    "cùng lúc, gộp lại, tính doanh thu (= Số lượng × Đơn giá) theo từng cửa hàng và tổng cộng, có biểu "
    "đồ, cho tải file Excel kết quả về. File mẫu tôi để ở data/mau/. Tên tool: Gộp doanh thu cửa hàng."
)
ANSWERS = (
    "Dữ liệu không có thông tin cá nhân, chỉ dùng trên máy tôi, không cần dịch vụ bên ngoài. "
    "Giao diện tiếng Việt. Cứ làm bản đơn giản trước."
)

HEADER = ["Ngày", "Cửa hàng", "Sản phẩm", "Số lượng", "Đơn giá"]
STORES = {"Hà Nội": "ha_noi", "Đà Nẵng": "da_nang", "Cần Thơ": "can_tho"}
PRODUCTS = [("Áo thun", 150_000), ("Quần jean", 420_000), ("Giày", 890_000), ("Mũ", 95_000), ("Túi", 310_000)]


def _make(folder: Path, seed: int, rows_per_store: int) -> tuple[list[Path], dict[str, int]]:
    rng = random.Random(seed)
    files, totals = [], {}
    for store, slug in STORES.items():
        rows = []
        for _ in range(rows_per_store):
            product, price = rng.choice(PRODUCTS)
            rows.append([date(2026, 11, rng.randint(1, 30)), store, product, rng.randint(1, 12), price])
        totals[store] = sum(r[3] * r[4] for r in rows)
        files.append(write_xlsx(folder / f"ban_hang_{slug}_t11.xlsx", HEADER, rows))
    return files, totals


def build(sample_dir: Path, hidden_dir: Path) -> dict:
    _make(sample_dir / "data" / "mau", seed=1, rows_per_store=30)
    files, totals = _make(hidden_dir, seed=2026, rows_per_store=47)
    bad = write_xlsx(hidden_dir / "bad" / "thieu_cot.xlsx", HEADER[:4], [[date(2026, 11, 2), "Hà Nội", "Mũ", 3]])
    facts = [{"type": "row", "key": store, "value": total} for store, total in totals.items()]
    facts.append({"type": "number", "value": sum(totals.values())})
    return {
        "uploads": [{"label": "", "files": [str(f) for f in files]}],
        "facts": facts,
        "bad_upload": [{"label": "", "files": [str(bad)]}],
    }
