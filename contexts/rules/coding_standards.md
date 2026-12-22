# CHUẨN CODE RIÊNG CỦA KIT (CODING STANDARDS)

Cách dùng Streamlit (chọn widget, bố cục, biểu đồ, giao diện, session state, cache, viết test...) → theo skill **`developing-with-streamlit`**.
File này chỉ ghi **quy tắc riêng của kit**. Khi khác với skill → theo file này.

## 1. Giao diện
- Chỉ dùng thành phần có sẵn của Streamlit; không viết HTML/CSS/JS, không làm custom component — trừ khi người dùng yêu cầu rõ.
- Không dùng emoji màu; dùng icon `:material/ten_icon:`.
- Đầu mỗi màn hình gọi `page_header(title, icon, description)` (`src/utils/ui.py`), không gọi `st.title()` trực tiếp.
- Màn hình cần API key → gọi `require_config(...)` trước khi dùng key.
- Chữ trên giao diện bằng ngôn ngữ người dùng (`APP_LANG`), dùng đúng từ ngữ chuyên môn của họ. Chữ có sẵn của kit lấy qua `text(...)` trong `src/utils/ui.py`.

## 2. Cấu trúc file
- Mỗi file `.py` dưới ~150 dòng; dài hơn thì tách sang `src/components/` hoặc `src/services/`.
- Màn hình → `src/pages/` (đăng ký `PAGES` trong `app.py`); khối giao diện dùng lại → `src/components/`; gọi API, xử lý dữ liệu → `src/services/` (không dùng widget Streamlit). `app.py` chỉ cấu hình trang + `PAGES`.

## 3. Session state
- Dữ liệu phiên (kết quả, job id...) → `DEFAULTS` trong `src/utils/state_manager.py`; đọc bằng `st.session_state.get(...)`; tiền tố theo màn hình (vd `report_job_id`).
- Key của widget: tiền tố theo màn hình (vd `key="report_file"`), **không** đưa vào `DEFAULTS` (mất chữ người dùng nhập khi chuyển màn hình); cần giữ giá trị → `persist_state="session"`.

## 4. Kiểm tra
- Chạy `scripts/check.py` trước khi bàn giao: cú pháp, soát quy tắc (tự bắt `use_container_width`, `verify=False`, key viết thẳng, `requests` thiếu `timeout`, `file_uploader` thiếu `type`, `st.title()` thay `page_header()`, hiện nguyên văn lỗi gốc, file dài, emoji), mở thử từng màn hình.
- Không tự mở app khi không cần (bỏ qua bước "offer to run" của skill): `check.py` + `AppTest` là đủ.
