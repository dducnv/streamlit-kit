"""Tổng hợp chấm công."""
import pandas as pd

REQUIRED = ["Mã NV", "Họ tên", "Ngày", "Giờ"]


def _minutes(value) -> int:
    hour, minute = str(value).strip()[:5].split(":")
    return int(hour) * 60 + int(minute)


def summarize(file) -> pd.DataFrame:
    try:
        data = pd.read_excel(file)
    except Exception as exc:
        raise ValueError(f"Không đọc được file {file.name}.") from exc
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError(f"File thiếu cột: {', '.join(missing)}")
    data["phut"] = data["Giờ"].map(_minutes)
    days = data.groupby(["Mã NV", "Họ tên", "Ngày"])["phut"].agg(["min", "max", "count"]).reset_index()
    days["cong"] = days["count"] >= 2
    days["muon"] = days["min"] > 8 * 60 + 10
    days["som"] = days["cong"] & (days["max"] < 17 * 60)
    out = days.groupby(["Mã NV", "Họ tên"])[["cong", "muon", "som"]].sum().reset_index()
    return out.rename(columns={"cong": "Ngày công", "muon": "Số lần đi muộn", "som": "Số lần về sớm"})
