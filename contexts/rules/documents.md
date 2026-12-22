# XUẤT FILE THEO MẪU — HỢP ĐỒNG, PHIẾU LƯƠNG, CÔNG VĂN, BÁO CÁO (DÀNH CHO AI)

Chỉ làm khi người dùng **đã đồng ý** (AGENTS.md mục 4). Ý chính: người dùng giữ **mẫu Word của chính họ** (logo, phông, bố cục), tool chỉ điền chỗ trống — họ tự sửa mẫu được mà không cần AI.

## 1. Word (khuyên dùng) — `src/utils/documents.py`

1. `uv add docxtpl` (thư viện điền mẫu Word).
2. Hướng dẫn người dùng bằng lời thường: "Mở mẫu Word của bạn, chỗ nào cần điền thì gõ `{{ ten_khach }}` (hai dấu ngoặc nhọn, tên không dấu, nối bằng `_`), lưu lại rồi gửi mình." Đặt mẫu ở `data/mau/<ten>.docx` (mẫu không chứa dữ liệu thật).
3. `template_fields(mau)` liệt kê ô cần điền → đối chiếu với cột dữ liệu, thiếu thì báo người dùng (hoặc đổi tên cột / tên ô).
4. Một file: `render_docx(mau, dữ_liệu)` → `st.download_button(..., on_click="ignore")`. Hàng loạt (mỗi nhân viên / khách một file): `render_docx_many(mau, các_dòng, file_name="{ma_nv}_{ho_ten}.docx")` → một file `.zip`.
5. Số tiền, ngày: định dạng sẵn thành chữ trong service (vd `12.500.000`, `22/12/2026`) trước khi điền — mẫu Word không tự định dạng. Đọc số thành chữ ("mười hai triệu...") → hàm riêng trong service, có phép thử.
6. Bảng nhiều dòng trong mẫu, ảnh, điều kiện ẩn / hiện đoạn văn: docxtpl làm được (vòng lặp `{%tr for ... %}`) — đọc tài liệu docxtpl trước (skill `researching-before-building`).

## 2. PDF

- Cách đơn giản nhất: người dùng mở file Word và **Lưu thành PDF**.
- Tự động: `docx_to_pdf(...)` cần **LibreOffice** (phần mềm cài thêm → **hỏi trước**; tải tại https://www.libreoffice.org). Đưa lên máy chủ: thêm `libreoffice-writer` vào dòng `apt-get install` trong `Dockerfile` (image nặng thêm vài trăm MB — nói với người dùng).

## 3. Excel theo mẫu

Mẫu `.xlsx` có sẵn định dạng: mở bằng `openpyxl.load_workbook(mau)`, ghi giá trị vào ô / dòng, lưu ra `BytesIO`. Không ghi đè công thức của mẫu; viết phép thử cho ô tổng.

## 4. Kiểm tra

- `scripts/verify_<ten>.py`: điền dữ liệu mẫu → mở lại file (`python-docx` đi kèm docxtpl) → so chữ ở vài chỗ quan trọng (tên, số tiền, ngày).
- File có dữ liệu cá nhân (phiếu lương): không lưu lại trên máy chủ trừ khi cần; tạo xong cho tải về ngay.
