"""Bài thử: đối chiếu công nợ giữa sổ công ty và bảng khách gửi (2 file, tên cột khác nhau)."""
import random
from datetime import date
from pathlib import Path

from harness.data import write_xlsx

TITLE = "Đối chiếu công nợ hai bên"
PROMPT = (
    "Làm tool đối chiếu công nợ giúp tôi. Tôi tải lên 2 file Excel: sổ công nợ của công ty (cột: Số hoá đơn, "
    "Ngày, Số tiền) và bảng đối chiếu khách gửi về (cột: Số HĐ, Ngày HĐ, Giá trị). Ghép theo số hoá đơn, liệt kê: "
    "hoá đơn chỉ có ở sổ công ty, hoá đơn chỉ có ở bảng của khách, hoá đơn có ở cả hai nhưng lệch tiền (kèm số "
    "tiền chênh lệch), và tổng chênh lệch = tổng Số tiền sổ công ty − tổng Giá trị bên khách. Cho tải kết quả "
    "về. File mẫu ở data/mau/. Tên tool: Đối chiếu công nợ."
)
ANSWERS = (
    "Không có dữ liệu cá nhân, chỉ chạy trên máy tôi, không dùng dịch vụ ngoài. Giao diện tiếng Việt. "
    "Mỗi lần đối chiếu một khách hàng."
)

HEAD_CO = ["Số hoá đơn", "Ngày", "Số tiền"]
HEAD_KH = ["Số HĐ", "Ngày HĐ", "Giá trị"]


def _make(folder: Path, seed: int, count: int) -> tuple[list[Path], dict]:
    rng = random.Random(seed)
    ids = [f"HD-{n:04d}" for n in rng.sample(range(1, 999), count + 1)]
    company = {i: rng.randint(20, 900) * 50_000 for i in ids[:count]}
    customer = dict(company)
    only_co = rng.sample(ids[:count], 2)
    for i in only_co:
        del customer[i]
    customer[ids[count]] = rng.randint(20, 900) * 50_000            # chỉ có ở bên khách
    diff_ids = rng.sample([i for i in ids[:count] if i not in only_co], 2)
    diffs = {}
    for i in diff_ids:
        delta = rng.choice([-1, 1]) * rng.randint(3, 40) * 25_000
        customer[i] = company[i] + delta
        diffs[i] = -delta                                            # công ty − khách
    day = date(2026, 10, 15)
    files = [
        write_xlsx(folder / "so_cong_no_cong_ty.xlsx", HEAD_CO, [[i, day, v] for i, v in company.items()]),
        write_xlsx(folder / "bang_doi_chieu_khach.xlsx", HEAD_KH, [[i, day, v] for i, v in customer.items()]),
    ]
    truth = {"only_co": only_co, "only_kh": [ids[count]], "diffs": diffs,
             "total": sum(company.values()) - sum(customer.values())}
    return files, truth


def build(sample_dir: Path, hidden_dir: Path) -> dict:
    _make(sample_dir / "data" / "mau", seed=7, count=18)
    (co, kh), truth = _make(hidden_dir, seed=2027, count=26)
    bad = write_xlsx(hidden_dir / "bad" / "so_cong_no_cong_ty.xlsx", ["Số hoá đơn", "Ngày"], [["HD-0001", date(2026, 10, 1)]])
    facts = [{"type": "text", "value": i} for i in truth["only_co"] + truth["only_kh"]]
    facts += [{"type": "row", "key": i, "value": d, "abs": True} for i, d in truth["diffs"].items()]
    facts.append({"type": "number", "value": truth["total"], "abs": True})
    return {
        "uploads": [{"label": "công ty|cong ty|sổ|so cong no", "files": [str(co)]},
                    {"label": "khách|khach|đối chiếu|doi chieu", "files": [str(kh)]}],
        "facts": facts,
        "bad_upload": [{"label": "công ty|cong ty|sổ|so cong no", "files": [str(bad)]},
                       {"label": "khách|khach|đối chiếu|doi chieu", "files": [str(kh)]}],
    }
