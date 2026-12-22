"""Điền dữ liệu vào MẪU WORD của chính người dùng (giữ nguyên định dạng), xuất một hoặc hàng loạt file.
ĐỀ XUẤT — chỉ dùng khi người dùng đồng ý (AGENTS.md mục 4). Cần thư viện: `uv add docxtpl`. Hướng dẫn: contexts/rules/documents.md

Người dùng mở Word, gõ chỗ cần điền dạng {{ ten_khach }}, {{ so_tien }}, lưu vào data/mau/<ten>.docx.

    from src.utils.documents import render_docx, render_docx_many, template_fields
    file_bytes = render_docx("data/mau/hop_dong.docx", {"ten_khach": "Công ty A", "so_tien": "12.500.000"})
    zip_bytes = render_docx_many("data/mau/phieu_luong.docx", rows, file_name="{ma_nv}_{ho_ten}.docx")
"""
import io
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

from src.utils.ui import text

TEXTS = {
    "vi": {
        "no_lib": "Tool chưa cài thư viện điền mẫu Word. Nhờ AI chạy: uv add docxtpl",
        "no_template": "Không tìm thấy file mẫu {name}.",
        "bad_template": "File mẫu {name} lỗi hoặc không phải file Word (.docx).",
        "missing": "Dữ liệu thiếu các ô mẫu cần: {fields}",
        "no_pdf": "Máy chưa có LibreOffice nên chưa xuất được PDF. Tải file Word rồi lưu thành PDF, "
                  "hoặc nhờ AI hướng dẫn cài LibreOffice.",
        "pdf_failed": "Không chuyển được sang PDF. Thử lại, hoặc tải file Word.",
    },
    "en": {
        "no_lib": "The Word template library is not installed. Ask your AI assistant to run: uv add docxtpl",
        "no_template": "Template file {name} was not found.",
        "bad_template": "Template file {name} is broken or is not a Word file (.docx).",
        "missing": "The data is missing fields the template needs: {fields}",
        "no_pdf": "LibreOffice is not installed, so PDF export is unavailable. Download the Word file and save it "
                  "as PDF, or ask your AI assistant to help install LibreOffice.",
        "pdf_failed": "Could not convert to PDF. Try again, or download the Word file.",
    },
}


def _template(path: str | Path):
    try:
        from docxtpl import DocxTemplate
    except ImportError as exc:
        raise ValueError(text("no_lib", TEXTS)) from exc
    path = Path(path)
    if not path.exists():
        raise ValueError(text("no_template", TEXTS, name=path.name))
    try:
        return DocxTemplate(str(path))
    except Exception as exc:
        raise ValueError(text("bad_template", TEXTS, name=path.name)) from exc


def template_fields(path: str | Path) -> set[str]:
    """Các ô {{ ... }} trong mẫu — dùng để báo người dùng mẫu cần những cột nào."""
    return set(_template(path).get_undeclared_template_variables())


def render_docx(path: str | Path, data: dict) -> bytes:
    """Điền một bộ dữ liệu vào mẫu, trả về nội dung file .docx (đưa vào st.download_button)."""
    document = _template(path)
    missing = sorted(set(document.get_undeclared_template_variables()) - set(data))
    if missing:
        raise ValueError(text("missing", TEXTS, fields=", ".join(missing)))
    document.render(data)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _safe_name(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|\r\n]+', "_", name).strip() or "file"


def render_docx_many(path: str | Path, rows: list[dict], file_name: str = "{stt}.docx") -> bytes:
    """Mỗi dòng dữ liệu một file Word, gói thành .zip. file_name dùng tên cột, vd "{ma_nv}_{ho_ten}.docx"."""
    buffer, used = io.BytesIO(), set()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, row in enumerate(rows, 1):
            name = _safe_name(file_name.format(stt=index, **row))
            if name in used:
                name = f"{Path(name).stem}_{index}{Path(name).suffix}"
            used.add(name)
            archive.writestr(name, render_docx(path, row))
    return buffer.getvalue()


def docx_to_pdf(docx_bytes: bytes, timeout: int = 120) -> bytes:
    """Chuyển .docx sang .pdf bằng LibreOffice (phần mềm cài thêm — hỏi người dùng trước; Docker: thêm libreoffice-writer)."""
    import shutil

    office = shutil.which("soffice") or shutil.which("libreoffice")
    mac_app = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
    office = office or (str(mac_app) if mac_app.exists() else None)
    if not office:
        raise ValueError(text("no_pdf", TEXTS))
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "file.docx"
        source.write_bytes(docx_bytes)
        try:
            subprocess.run([office, "--headless", "--convert-to", "pdf", "--outdir", folder, str(source)],
                           capture_output=True, timeout=timeout, check=True)
            return (Path(folder) / "file.pdf").read_bytes()
        except (subprocess.SubprocessError, OSError) as exc:
            raise ValueError(text("pdf_failed", TEXTS)) from exc
