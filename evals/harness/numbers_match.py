"""So khớp đáp án với những gì tool hiển thị: số viết kiểu 1.234.567 / 1,234,567 / 1234567.0 đều nhận."""
import math
import re

NUMBER_CELL = re.compile(r"\s*[-−]?[\d.,]+\s*(đ|₫|vnđ|vnd|đồng)?\s*", re.I)
TOKEN = re.compile(r"[-−]?\d[\d.,]*")


def readings(token: str) -> set[float]:
    """Các cách hiểu một chuỗi số: dấu chấm/phẩy là phân cách nghìn hoặc thập phân."""
    t = token.strip().replace("−", "-").rstrip(".,")
    out = set()
    for candidate in (t.replace(".", "").replace(",", ""), t.replace(",", ""), t.replace(".", "").replace(",", ".")):
        try:
            out.add(float(candidate))
        except ValueError:
            pass
    return out


def cell_numbers(value) -> set[float]:
    """Số trong một ô bảng: ô kiểu số, hoặc ô chữ chỉ gồm một con số (bỏ qua '08:15', 'HD-0012'...)."""
    if isinstance(value, bool) or value is None:
        return set()
    if isinstance(value, (int, float)) or type(value).__module__ == "numpy":
        try:
            number = float(value)
        except (TypeError, ValueError):
            return set()
        return set() if math.isnan(number) else {number}
    text = str(value)
    if NUMBER_CELL.fullmatch(text):
        return readings(re.sub(r"[^\d.,\-−]", "", text))
    return set()


def text_numbers(text: str) -> set[float]:
    found = set()
    for token in TOKEN.findall(text):
        found |= readings(token)
    return found


def close(numbers: set[float], fact: dict) -> bool:
    target, tol = float(fact["value"]), float(fact.get("tol", 0.5))
    if fact.get("abs"):
        return any(abs(abs(n) - abs(target)) <= tol for n in numbers)
    return any(abs(n - target) <= tol for n in numbers)


def norm(text) -> str:
    return " ".join(str(text).casefold().split())


def _row_hit(frame, fact: dict) -> bool:
    key = norm(fact["key"])
    df = frame.reset_index()
    cols = [str(c) for c in df.columns]
    wanted = [i for i, c in enumerate(cols) if fact.get("col") and re.search(fact["col"], c, re.I)]
    use = wanted or list(range(len(cols)))
    for _, row in df.iterrows():
        values = list(row.values)
        if any(key in norm(v) for v in values if isinstance(v, str)):
            if close(set().union(*(cell_numbers(values[i]) for i in use)), fact):
                return True
    for i, name in enumerate(cols):                      # bảng xoay ngang: khoá nằm ở tên cột
        if key in norm(name) and close(set().union(*(cell_numbers(v) for v in df.iloc[:, i])), fact):
            return True
    return False


def find_fact(fact: dict, frames: list, lines: list[str]) -> bool:
    kind = fact["type"]
    if kind == "text":
        key = norm(fact["value"])
        return any(key in norm(line) for line in lines) or any(
            key in norm(v) for f in frames for v in f.reset_index().astype(str).values.ravel())
    if kind == "number":
        return any(close(text_numbers(line), fact) for line in lines) or any(
            close(cell_numbers(v), fact) for f in frames for v in f.values.ravel())
    if kind == "row":
        key = norm(fact["key"])
        return any(_row_hit(f, fact) for f in frames) or any(
            key in norm(line) and close(text_numbers(line), fact) for line in lines)
    raise ValueError(f"loại đáp án lạ: {kind}")
