# TIÊU CHUẨN CODE SẠCH & UI DESIGN CHUYÊN NGHIỆP (CODING & UI STANDARDS)

File này quy định chuẩn viết code và chuẩn thiết kế giao diện Streamlit chuyên nghiệp, mượt mà và tối ưu UX/UI.

## 1. Chuẩn Thiết Kế Giao Diện (Executive Professional UI & Material Icons)
- **NGHIÊM CẤM DÙNG EMOJI MÀU SẮC RƯỜM RÀ**: Tuyệt đối không dùng emoji màu sắc (như 🚀, 📈, 📊, ⚡, 🔑...). Emoji khiến giao diện bị lộn xộn và kém sang.
- **SỬ DỤNG STREAMLIT NATIVE MATERIAL ICONS (`:material/icon_name:`)**:
  - Streamlit hỗ trợ sẵn bộ icon vector Google Material Symbols cao cấp qua cú pháp `:material/icon_name:`.
  - Tiêu đề & Header: `st.title(":material/analytics: Dashboard Thống Kê")`
  - Nút bấm: `st.button("Xuất Báo Cáo", icon=":material/download:")`
  - Các tab & Sidebar: `st.tabs([":material/bar_chart: Biểu Đồ", ":material/table_view: Chi Tiết"])`
  - Danh sách icon chuẩn: `:material/dashboard:`, `:material/analytics:`, `:material/trending_up:`, `:material/calendar_today:`, `:material/filter_alt:`, `:material/key:`, `:material/table_view:`, `:material/download:`, `:material/refresh:`.
- **Dùng Các Widget Hiện Đại (Modern Streamlit Components)**:
  - Dùng `st.segmented_control` thay cho `st.radio(..., horizontal=True)` để tạo bộ chọn pill hiện đại.
  - Dùng `st.pills` cho các lựa chọn lọc nhanh.
  - Dùng `st.container(border=True)` để nhóm các thẻ thông tin dạng Card sạch sẽ.
- **Phân bổ Typography & Size rõ ràng**:
  - `st.title()`: Mỗi màn hình đúng 1 lần, thông qua `page_header(...)` — không gọi `st.title()` trực tiếp.
  - `st.subheader()`: Dùng cho tiêu đề các khối/chức năng chính.
  - `st.caption()`: Dùng cho mô tả phụ, nguồn dữ liệu hoặc chú thích nhỏ.
  - Sử dụng khoảng cách (spacing) đồng nhất với `st.divider()` và `st.columns()` để giao diện có bố cục mạch lạc, chuyên nghiệp.
- **Đầu mỗi màn hình** gọi `page_header(title, icon, description)` trong `src/utils/ui.py`.
- **Không dùng `use_container_width`** (đã bị bỏ) — dùng `width="stretch"`.
- **Dùng Widget Native Chuẩn UI**:
  - Thẻ số liệu KPI: Dùng `st.metric(label=..., value=..., delta=...)`.
  - Bảng dữ liệu: Dùng `st.dataframe()` với cấu hình cột rõ ràng.
  - Biểu đồ: Dùng `st.line_chart` hoặc `st.bar_chart` với tham số `x` và `y` được chỉ định rõ ràng.

## 2. Tiết Kiệm Token & Cấu Trúc File
- **Kích thước file ngắn gọn**: Mỗi file `.py` tối đa ~150 dòng. Dài hơn thì tách sang `src/components/` hoặc `src/services/`.
- **Tách biệt UI và Logic**:
  - Màn hình Streamlit -> `src/pages/` (đăng ký trong `PAGES` ở `app.py`); khối UI dùng lại -> `src/components/`.
  - Logic tính toán, gọi API, xử lý dữ liệu -> `src/services/` (không dùng widget Streamlit).
  - Dữ liệu phiên (kết quả, job id...) -> khai báo mặc định trong `DEFAULTS` ở `src/utils/state_manager.py`.
- `app.py` chỉ chứa cấu hình trang và danh sách `PAGES`.

## 3. Kiểm Tra Lỗi & Session State An Toàn
- **Tự kiểm tra**: Chạy `scripts/check.py` bằng Python của `.venv` (kiểm tra cú pháp, soát quy tắc, mở thử từng màn hình) trước khi bàn giao. Script không bấm nút — luồng chính cần tự chạy thử thêm.
- **Session state**: Dữ liệu phiên khai báo trong `DEFAULTS` (`src/utils/state_manager.py`); đọc bằng `st.session_state.get(...)`. Đặt tên có tiền tố theo màn hình, ví dụ `report_job_id`.
- **Key của widget**: Đặt tiền tố theo màn hình (ví dụ `key="report_file"`). KHÔNG đưa vào `DEFAULTS` (sẽ mất chữ người dùng nhập khi chuyển màn hình); cần giữ giá trị thì dùng `persist_state="session"`.
