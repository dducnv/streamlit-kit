"""Ẩn danh dữ liệu TRƯỚC khi gửi ra dịch vụ bên ngoài (AI, API). Xem security_rules.md mục 5.

    from src.utils.privacy import anonymize, anonymize_table
    anonymize("Gọi 0912 345 678 hoặc an@gmail.com")   # -> "Gọi [SĐT] hoặc [email]"
    anonymize_table(df, drop=["Họ tên", "Địa chỉ"], mask=["Nội dung"])   # bỏ hẳn cột / che trong cột chữ

Lưu ý: không tự nhận ra TÊN người trong câu văn — bỏ hẳn cột tên bằng drop=[...]. Chỉ là lớp bảo vệ thêm,
không thay cho việc hỏi người dùng có đồng ý gửi dữ liệu ra ngoài không.
"""
import re

import pandas as pd

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\d)")
ID_NUMBER = re.compile(r"(?<!\d)(?:\d{12}|\d{9})(?!\d)")  # CCCD 12 số / CMND 9 số


def anonymize(text: str, ids: bool = True) -> str:
    """Che email, số điện thoại, số giấy tờ. ids=False khi văn bản có số tiền dài 9/12 chữ số dễ bị che nhầm."""
    if not isinstance(text, str):
        return text
    text = EMAIL.sub("[email]", text)
    text = PHONE.sub("[SĐT]", text)
    return ID_NUMBER.sub("[số giấy tờ]", text) if ids else text


def anonymize_table(frame: pd.DataFrame, drop: list[str] | None = None, mask: list[str] | None = None,
                    ids: bool = True) -> pd.DataFrame:
    """Bản sao đã ẩn danh: bỏ các cột drop, che email / SĐT / số giấy tờ trong các cột mask."""
    result = frame.drop(columns=[c for c in (drop or []) if c in frame.columns])
    for column in mask or []:
        if column in result.columns:
            result[column] = result[column].map(lambda value: anonymize(value, ids))
    return result
