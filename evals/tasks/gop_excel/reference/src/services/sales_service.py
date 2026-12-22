"""Gộp file bán hàng và tính doanh thu."""
import pandas as pd

REQUIRED = ["Ngày", "Cửa hàng", "Sản phẩm", "Số lượng", "Đơn giá"]


def read_files(files) -> pd.DataFrame:
    frames = []
    for file in files:
        try:
            frame = pd.read_excel(file)
        except Exception as exc:
            raise ValueError(f"Không đọc được file {file.name}. Hãy chọn file Excel (.xlsx).") from exc
        missing = [c for c in REQUIRED if c not in frame.columns]
        if missing:
            raise ValueError(f"File {file.name} thiếu cột: {', '.join(missing)}")
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True)
    data["Doanh thu"] = data["Số lượng"] * data["Đơn giá"]
    return data


def revenue_by_store(data: pd.DataFrame) -> pd.DataFrame:
    return data.groupby("Cửa hàng", as_index=False)["Doanh thu"].sum()
