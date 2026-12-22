"""Đối chiếu công nợ."""
import pandas as pd

COMPANY = {"Số hoá đơn": "id", "Số tiền": "co"}
CUSTOMER = {"Số HĐ": "id", "Giá trị": "kh"}


def _read(file, columns: dict) -> pd.DataFrame:
    try:
        frame = pd.read_excel(file)
    except Exception as exc:
        raise ValueError(f"Không đọc được file {file.name}.") from exc
    missing = [c for c in columns if c not in frame.columns]
    if missing:
        raise ValueError(f"File {file.name} thiếu cột: {', '.join(missing)}")
    return frame[list(columns)].rename(columns=columns)


def reconcile(company_file, customer_file) -> dict:
    co, kh = _read(company_file, COMPANY), _read(customer_file, CUSTOMER)
    merged = co.merge(kh, on="id", how="outer")
    both = merged.dropna()
    diff = both[both["co"] != both["kh"]].assign(chenh=lambda d: d["co"] - d["kh"])
    return {
        "only_co": merged[merged["kh"].isna()][["id", "co"]].rename(columns={"id": "Số hoá đơn", "co": "Số tiền"}),
        "only_kh": merged[merged["co"].isna()][["id", "kh"]].rename(columns={"id": "Số hoá đơn", "kh": "Giá trị"}),
        "diff": diff.rename(columns={"id": "Số hoá đơn", "co": "Sổ công ty", "kh": "Bên khách", "chenh": "Chênh lệch"}),
        "total": co["co"].sum() - kh["kh"].sum(),
    }
