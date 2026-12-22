---
name: verifying-tool-results
description: "Dùng sau khi viết xong hoặc sửa luồng chính của tool (xử lý file, tính toán, gọi API, tạo file), TRƯỚC khi báo 'đã xong'. Chạy luồng chính với dữ liệu mẫu có kết quả biết trước, so khớp từng con số, thử cả trường hợp lỗi, báo trung thực. Use to verify a tool's main flow produces correct results before handing off."
---

# XÁC THỰC KẾT QUẢ TRƯỚC KHI BÀN GIAO

`scripts/check.py` chỉ mở từng màn hình, **không bấm nút** — nó không biết tool tính đúng hay sai. Skill này kiểm tra **kết quả** của luồng chính, rồi lưu thành `scripts/verify_<ten>.py` để `check.py` tự chạy lại mỗi lần.

## 1. Chuẩn bị dữ liệu mẫu

1. **Xin người dùng** một file mẫu nhỏ (5–20 dòng) **kèm kết quả họ đã biết** (vd "tổng cột A = 1.250", "dòng 3 phải bị cảnh báo"). Dữ liệu nhạy cảm → xin bản đã ẩn danh.
2. **Không có mẫu** → tự tạo dữ liệu giả, nhỏ, đủ các trường hợp:
   - Bình thường.
   - Ô trống, chữ trong cột số, ngày nhiều kiểu viết (`01/02/2025`, `2025-02-01`), số có dấu phân cách (`1.250.000`).
   - Dòng trùng lặp; file thiếu cột cần thiết; file rỗng.
3. **Tính tay** kết quả mong đợi cho vài dòng tiêu biểu (ghi rõ phép tính).
4. Lưu mẫu ở `data/samples/` để lần sau chạy lại. **Chỉ** dữ liệu giả hoặc đã ẩn danh.

## 2. Chạy luồng chính

1. **Gọi thẳng hàm trong `src/services/`** bằng Python của `.venv` (không cần mở giao diện), vd:
   `<python của .venv> -c "from src.services.report_service import summarize; print(summarize('data/samples/mau.xlsx'))"`
2. **So khớp từng con số** với kết quả mong đợi. Lệch → tìm nguyên nhân, sửa, chạy lại đến khi khớp. Không "làm tròn cho khớp".
3. **Trường hợp lỗi**: service phải `raise` lỗi rõ ràng (vd "file thiếu cột Ngày"), **không** im lặng trả kết quả sai.
4. **Cần thao tác trên giao diện** → dùng `streamlit.testing.v1.AppTest`: bấm nút `at.button(key="...").click().run()`; tải file `at.file_uploader[0].upload("mau.csv", du_lieu_bytes, "text/csv").run()` (thứ tự: tên file, nội dung, loại file); chọn `at.selectbox(key="...").set_value(...).run()`. Hoặc chạy nền app như `AGENTS.md` mục 2.
5. **API trả phí** → chỉ gọi thật khi người dùng đồng ý, mặc định thử với 1 mục nhỏ nhất. Chưa có khoá → ghi "chưa thử được với API thật".
6. **Lưu phần kiểm tra thành `scripts/verify_<ten>.py`** bằng `scripts/expect.py` (mỗi trường hợp: tên dễ hiểu với người dùng, hàm, kết quả mong đợi hoặc `raises=ValueError`):
   ```python
   from expect import Case, run_cases              # dòng đầu tiên
   from src.services.report_service import summarize

   run_cases("Báo cáo doanh thu", [
       Case("Tổng doanh thu file mẫu", lambda: summarize("data/samples/mau.xlsx")["Tổng"], 12_500_000),
       Case("File thiếu cột Đơn giá phải báo lỗi", lambda: summarize("data/samples/thieu_cot.xlsx"), raises=ValueError),
   ], sample="data/samples/mau.xlsx")
   ```
   `check.py` tự chạy mọi `scripts/verify_*.py` → lần sửa sau làm hỏng phép tính sẽ bị phát hiện ngay. Kết quả được ghi vào `data/samples/ket_qua_kiem_tra.json` (lên Git) và tool **hiện cho người dùng** ở thanh bên ("Đã kiểm tra kết quả: 5/5 đạt", mở ra xem từng phép thử) — nên đặt tên trường hợp bằng lời người dùng hiểu.

## 3. Báo cho người dùng

- Bảng ngắn: **trường hợp thử → kết quả mong đợi → kết quả của tool → đạt / không đạt**.
- Nói rõ phần **chưa thử được** và lý do (chưa có khoá, chưa có dữ liệu thật...). Còn phần chưa thử → không báo "đã xong" như đã kiểm tra đầy đủ.
- Ghi vào mục mới trong `contexts/features/feature_log.md`: `- Đã xác thực: <dữ liệu mẫu nào, kết quả ra sao>`.
