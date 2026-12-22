"""Ghép các trang trong _pages/<ngôn ngữ>/ thành file HTML + sitemap.xml.

Mỗi file _pages/<lang>/<ten>.html bắt đầu bằng khối:
<!--meta
{"key": "guide", "title": "...", "description": "...", "out": "huong-dan.html", ...}
-->
rồi tới phần thân trang. Các trang cùng "key" là bản dịch của nhau: script tự thêm
nút chuyển ngôn ngữ và thẻ hreflang. Thêm ngôn ngữ mới: thêm mục vào LANGS + thư mục _pages/<lang>/.

Chạy: python3 _build.py
"""
import html
import json
import posixpath
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://dducnv.github.io/streamlit-kit"
REPO = "https://github.com/dducnv/streamlit-kit"
DEFAULT_LANG = "vi"

LANGS = {
    "vi": {
        "name": "Tiếng Việt", "locale": "vi_VN", "og": "og-vi.png", "github": "Xem trên GitHub",
        "nav": [("guide", "", "Hướng dẫn"), ("home", "#vi-du", "Ví dụ"), ("home", "#hoi-dap", "Hỏi đáp")],
        "footer": [("home", "Trang chủ"), ("guide", "Hướng dẫn cho người mới"), ("accounting", "Tool cho kế toán"),
                   ("hr", "Tool cho nhân sự"), ("sellers", "Tool cho bán hàng online")],
        "note": "Streamlit Kit là dự án mã nguồn mở độc lập (giấy phép MIT), không phải sản phẩm chính thức của Streamlit hay Snowflake.",
    },
    "en": {
        "name": "English", "locale": "en_US", "og": "og.png", "github": "View on GitHub",
        "nav": [("guide", "", "Guide"), ("home", "#examples", "Examples"), ("home", "#faq", "FAQ")],
        "footer": [("home", "Home"), ("guide", "Beginner guide"), ("accounting", "Tools for accountants"),
                   ("hr", "Tools for HR"), ("sellers", "Tools for online sellers")],
        "note": "Streamlit Kit is an independent open-source project (MIT license), not an official Streamlit or Snowflake product.",
    },
}


def public_url(out: str) -> str:
    url = f"{BASE}/{out}"
    return url[: -len("index.html")] if url.endswith("index.html") else url


def rel(from_out: str, to_out: str) -> str:
    """Đường dẫn tương đối từ trang from_out tới file to_out (đều tính từ thư mục gốc)."""
    path = posixpath.relpath(to_out, posixpath.dirname(from_out) or ".")
    if path == "index.html" or path.endswith("/index.html"):
        path = path[: -len("index.html")] or "./"
    return path


def render(meta: dict, body: str, pages: dict) -> str:
    lang, key, out = meta["lang"], meta["key"], meta["out"]
    cfg = LANGS[lang]
    title = html.escape(meta["title"])
    desc = html.escape(meta["description"])
    og = f"{BASE}/assets/{meta.get('og', cfg['og'])}"
    versions = pages.get(key, {})

    alternates = "".join(
        f'<link rel="alternate" hreflang="{code}" href="{public_url(m["out"])}">\n' for code, m in versions.items()
    )
    if DEFAULT_LANG in versions:
        alternates += f'<link rel="alternate" hreflang="x-default" href="{public_url(versions[DEFAULT_LANG]["out"])}">\n'
    jsonld = "".join(
        f'<script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>\n'
        for block in meta.get("jsonld", [])
    )

    def link(target_key: str, anchor: str = "") -> str:
        target = pages.get(target_key, {}).get(lang)
        return rel(out, target["out"]) + anchor if target else "#"

    nav = "".join(f'<a href="{link(k, a)}">{t}</a>' for k, a, t in cfg["nav"])
    switch = "".join(
        f'<a class="lang" hreflang="{code}" lang="{code}" href="{rel(out, m["out"])}">{LANGS[code]["name"]}</a>'
        for code, m in versions.items() if code != lang
    )
    foot = "".join(f'<a href="{link(k)}">{t}</a>' for k, t in cfg["footer"])
    asset = posixpath.relpath("assets", posixpath.dirname(out) or ".") + "/"
    root = "" if "/" not in out else "../" * out.count("/")

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{public_url(out)}">
{alternates}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{public_url(out)}">
<meta property="og:image" content="{og}">
<meta property="og:locale" content="{cfg['locale']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{asset}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{root}favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="{asset}apple-touch-icon.png">
<link rel="stylesheet" href="{asset}style.css">
{jsonld}</head>
<body>
<header class="top"><div class="wrap">
  <a class="logo" href="{link('home')}"><img src="{asset}favicon.svg" alt=""><span>Streamlit <em>Kit</em></span></a>
  <nav class="nav">{nav}{switch}<a class="gh" href="{REPO}">{cfg['github']}</a></nav>
</div></header>
<main>
{body.strip()}
</main>
<footer><div class="wrap">
  <div class="links">{foot}{switch}<a href="{REPO}">GitHub</a></div>
  <p>{cfg['note']}</p>
</div></footer>
</body>
</html>
"""


def main() -> None:
    entries = []
    for src in sorted((ROOT / "_pages").glob("*/*.html")):
        text = src.read_text(encoding="utf-8")
        found = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", text, re.S)
        if not found:
            raise SystemExit(f"{src}: thiếu khối <!--meta ... -->")
        meta = json.loads(found.group(1))
        meta["lang"] = src.parent.name
        if meta["lang"] not in LANGS:
            raise SystemExit(f"{src}: ngôn ngữ '{meta['lang']}' chưa có trong LANGS")
        entries.append((meta, text[found.end():]))

    pages: dict = {}
    for meta, _ in entries:
        pages.setdefault(meta["key"], {})[meta["lang"]] = meta

    for meta, body in entries:
        target = ROOT / meta["out"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(meta, body, pages), encoding="utf-8")
        print("[OK]", meta["out"])

    today = date.today().isoformat()
    items = ""
    for meta, _ in entries:
        links = "".join(
            f'    <xhtml:link rel="alternate" hreflang="{code}" href="{public_url(m["out"])}"/>\n'
            for code, m in pages[meta["key"]].items()
        )
        items += f"  <url>\n    <loc>{public_url(meta['out'])}</loc>\n    <lastmod>{today}</lastmod>\n{links}  </url>\n"
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{items}</urlset>\n",
        encoding="utf-8",
    )
    print("[OK] sitemap.xml")


if __name__ == "__main__":
    main()
