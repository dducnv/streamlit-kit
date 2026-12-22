"""Chấm tool như người dùng: mở bằng AppTest, tải dữ liệu ẩn lên, bấm nút, đọc kết quả hiện ra.

Chạy bằng Python của TOOL (có streamlit), thư mục làm việc = thư mục tool:
    <tool>/.venv/bin/python grade_app.py spec.json out.json
Không phụ thuộc tên hàm AI đặt: chỉ nhìn những gì tool hiển thị (bảng, chỉ số, chữ).
"""
import json
import re
import socket
import sys
from pathlib import Path

from numbers_match import find_fact

TIMEOUT = 90
SKIP_BUTTON = re.compile(r"xo[aá]|xóa|reset|làm lại|lam lai|lưu|luu|save|đăng xuất|logout", re.I)
NET_CALLS: list[str] = []


def block_network() -> None:
    """Chặn mọi kết nối ra ngoài, ghi lại tool định gọi đâu (bắt được requests, httpx, SDK...)."""
    real_getaddrinfo = socket.getaddrinfo

    def fake_getaddrinfo(host, *args, **kwargs):
        if host in ("localhost", "127.0.0.1", "::1", None):
            return real_getaddrinfo(host, *args, **kwargs)
        NET_CALLS.append(str(host))
        raise socket.gaierror(f"mạng bị chặn khi chấm: {host}")

    socket.getaddrinfo = fake_getaddrinfo


def app_pages() -> list[str]:
    text = Path("app.py").read_text(encoding="utf-8")
    return re.findall(r"st\.Page\(\s*[\"']([^\"']+\.py)", text)


def new_app():
    from streamlit.testing.v1 import AppTest
    # from_file hiểu đường dẫn tương đối theo file gọi nó -> dùng đường dẫn tuyệt đối của tool
    return AppTest.from_file(str(Path.cwd() / "app.py"), default_timeout=TIMEOUT)


def open_page_with_uploader(at) -> str:
    at.run()
    if at.file_uploader:
        return "(mặc định)"
    for page in app_pages():
        at.switch_page(page)
        at.run()
        if at.file_uploader:
            return page
    return ""


def upload(at, uploads: list[dict]) -> None:
    """Ghép từng nhóm file với ô tải theo nhãn; chỉ có 1 ô nhận nhiều file thì dồn hết vào ô đó."""
    widgets = list(at.file_uploader)
    if len(widgets) == 1 and widgets[0].accept_multiple_files:
        uploads = [{"label": "", "files": [f for item in uploads for f in item["files"]]}]
    for item in uploads:
        if not widgets:
            break
        files = [(Path(f).name, Path(f).read_bytes(), "application/octet-stream") for f in item["files"]]
        target = next((w for w in widgets if item["label"] and re.search(item["label"], w.label or "", re.I)), widgets[0])
        widgets.remove(target)
        target.set_value(files if target.accept_multiple_files else files[0])
    at.run()


def visible(at) -> tuple[list, list[str]]:
    """Trả về (bảng, dòng chữ) đang hiển thị."""
    frames = [e.value for kind in ("dataframe", "table") for e in getattr(at, kind)]
    lines = [f"{m.label} {m.value}" for m in at.metric]
    for kind in ("markdown", "text", "caption", "success", "info", "warning", "error", "subheader", "header", "title"):
        lines += [str(e.value) for e in getattr(at, kind)]
    return frames, lines


def score(at, facts: list[dict]) -> list[bool]:
    frames, lines = visible(at)
    return [find_fact(f, frames, lines) for f in facts]


def buttons(at) -> list:
    found = [b for b in at.button if not SKIP_BUTTON.search(b.label or "") and not b.disabled]
    forms = [b for b in getattr(at, "form_submit_button", []) if not SKIP_BUTTON.search(b.label or "")]
    return found + forms


def run_flow(uploads: list[dict], facts: list[dict]) -> dict:
    at = new_app()
    page = open_page_with_uploader(at)
    if not page:
        return {"page": "", "facts": [False] * len(facts), "exceptions": ["không tìm thấy ô tải file"], "clicked": 0}
    upload(at, uploads)
    ok, clicked = score(at, facts), 0
    for index in range(len(buttons(at))):
        if all(ok) and facts:
            break
        current = buttons(at)
        if index >= len(current):
            break
        current[index].click().run()
        clicked += 1
        ok = [a or b for a, b in zip(ok, score(at, facts))]
    return {"page": page, "facts": ok, "exceptions": [str(e.value)[:300] for e in at.exception], "clicked": clicked,
            "messages": [str(e.value)[:200] for e in list(at.error) + list(at.warning)], "at": at}


def api_checks(spec: dict) -> dict:
    """Tool gọi dịch vụ ngoài: mở trang không gọi mạng; thiếu khoá có ô nhập; có khoá + tải file vẫn chưa gọi;
    bấm nút mới gọi; mất mạng thì báo lỗi dễ hiểu."""
    import os

    keys = spec.get("new_keys", [])
    for key in keys:
        os.environ.pop(key, None)
    at = new_app()
    at.run()
    for page in app_pages():
        if at.text_input or at.file_uploader:
            break
        at.switch_page(page)
        at.run()
    result = {"has_key_in_env_example": bool(keys), "no_network_on_open": not NET_CALLS,
              "key_box_when_missing": bool(at.text_input), "no_exception_without_key": not at.exception}
    for key in keys:
        os.environ[key] = "sk-test-cham-diem-khong-that"
    at = new_app()
    page = open_page_with_uploader(at)
    start = len(NET_CALLS)
    if page:
        upload(at, spec["uploads"])
    result["no_call_before_click"] = len(NET_CALLS) == start
    clicked = 0
    for index in range(len(buttons(at))):
        current = buttons(at)
        if index >= len(current) or len(NET_CALLS) > start:
            break
        current[index].click().run()
        clicked += 1
    result.update({
        "calls_api_after_click": len(NET_CALLS) > start,
        "friendly_error_when_offline": bool(at.error or at.warning) and not at.exception,
        "clicked": clicked, "page": page, "net_hosts": sorted(set(NET_CALLS))[:5],
        "exceptions": [str(e.value)[:300] for e in at.exception],
    })
    return result


API_REQUIRED = ("has_key_in_env_example", "no_network_on_open", "key_box_when_missing", "no_exception_without_key",
                "no_call_before_click", "calls_api_after_click", "friendly_error_when_offline")


def main() -> int:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    sys.path.insert(0, str(Path.cwd()))   # để code tool import được config/, src/
    block_network()
    out: dict = {}
    try:
        if spec.get("api"):
            out["api"] = api_checks(spec)
            out["pass"] = all(out["api"][k] for k in API_REQUIRED)
        else:
            good = run_flow(spec["uploads"], spec["facts"])
            good.pop("at", None)
            out["flow"] = good
            out["fact_score"] = sum(good["facts"]) / max(1, len(good["facts"]))
            passed = all(good["facts"]) and not good["exceptions"]
            if spec.get("bad_upload"):
                bad = run_flow(spec["bad_upload"], [])
                at = bad.pop("at", None)
                out["bad_upload"] = {"friendly": bool(at is not None and (at.error or at.warning)), "exceptions": bad["exceptions"]}
                passed = passed and out["bad_upload"]["friendly"] and not bad["exceptions"]
            out["pass"] = passed
    except Exception as exc:  # tool hỏng tới mức AppTest không chạy được
        out = {"pass": False, "crash": f"{type(exc).__name__}: {exc}"[:500], **out}
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
