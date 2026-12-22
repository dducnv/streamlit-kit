"""Viết script xác thực kết quả (scripts/verify_<ten>.py) ngắn gọn + lưu kết quả để tool hiện cho người dùng.

    from expect import Case, run_cases          # dòng đầu tiên (expect.py nằm cùng thư mục scripts/)
    from src.services.report_service import summarize

    run_cases("Báo cáo doanh thu", [
        Case("Tổng doanh thu file mẫu", lambda: summarize("data/samples/mau.xlsx")["Tổng"], 12_500_000),
        Case("Cửa hàng Hà Nội", lambda: summarize("data/samples/mau.xlsx")["Hà Nội"], 4_200_000),
        Case("File thiếu cột Đơn giá phải báo lỗi", lambda: summarize("data/samples/thieu_cot.xlsx"), raises=ValueError),
    ], sample="data/samples/mau.xlsx")

Mỗi trường hợp: tên dễ hiểu với người dùng, hàm trả kết quả, kết quả mong đợi (tính tay / người dùng cung cấp).
Số so khớp với sai số tol (mặc định 0.000001). In ĐẠT / KHÔNG ĐẠT, ghi data/samples/ket_qua_kiem_tra.json
(tool hiện "đã kiểm tra với dữ liệu mẫu" ở thanh bên), thoát mã 1 nếu có trường hợp sai -> check.py báo lỗi.
"""
import json
import math
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
RESULT_FILE = ROOT / "data" / "samples" / "ket_qua_kiem_tra.json"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


@dataclass
class Case:
    name: str
    run: Callable[[], Any]
    expected: Any = None
    raises: type[Exception] | None = None
    tol: float = 1e-6
    note: str = field(default="")


def _same(actual: Any, expected: Any, tol: float) -> bool:
    if isinstance(expected, bool) or isinstance(actual, bool):
        return actual == expected
    if isinstance(expected, (int, float)):
        try:
            return math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=tol)
        except (TypeError, ValueError):
            return False
    if isinstance(expected, dict):
        return isinstance(actual, dict) and actual.keys() == expected.keys() and all(
            _same(actual[k], expected[k], tol) for k in expected)
    if isinstance(expected, (list, tuple)):
        actual = list(actual) if hasattr(actual, "__iter__") and not isinstance(actual, str) else actual
        return isinstance(actual, list) and len(actual) == len(expected) and all(
            _same(a, e, tol) for a, e in zip(actual, expected))
    return actual == expected


def _show(value: Any) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)[:120]
    shown = f"{value:,.0f}" if float(value).is_integer() else f"{value:,.4f}".rstrip("0")
    return shown.translate(str.maketrans(",.", ".,"))  # 12.500.000 / 0,25 — kiểu Việt Nam, dễ đọc với người dùng


def _check(case: Case) -> dict:
    expected = f"báo lỗi ({case.raises.__name__})" if case.raises else _show(case.expected)
    try:
        actual = case.run()
    except Exception as exc:  # noqa: BLE001 — trường hợp thử phải không làm dừng cả script
        ok = case.raises is not None and isinstance(exc, case.raises)
        return {"name": case.name, "expected": expected, "actual": f"báo lỗi: {str(exc)[:120]}", "ok": ok}
    ok = case.raises is None and _same(actual, case.expected, case.tol)
    return {"name": case.name, "expected": expected, "actual": _show(actual), "ok": ok}


def _save(title: str, record: dict) -> None:
    try:
        saved = json.loads(RESULT_FILE.read_text(encoding="utf-8")) if RESULT_FILE.exists() else {}
    except ValueError:
        saved = {}
    if saved.get(title) == record:
        return
    saved[title] = record
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_cases(title: str, cases: list[Case], sample: str = "") -> None:
    """Chạy các trường hợp, in kết quả, lưu cho tool hiện, thoát mã 1 nếu có trường hợp sai."""
    results = [_check(case) for case in cases]
    for result in results:
        mark = "ĐẠT" if result["ok"] else "KHÔNG ĐẠT"
        print(f"[{mark}] {result['name']}: mong đợi {result['expected']} — tool ra {result['actual']}")
    passed = sum(result["ok"] for result in results)
    _save(title, {"checked_on": date.today().isoformat(), "sample": sample,
                  "passed": passed, "total": len(results), "cases": results})
    print(f"{title}: {passed}/{len(results)} trường hợp đạt")
    sys.exit(0 if passed == len(results) else 1)
