---
name: researching-before-building
description: "Dùng TRƯỚC khi viết code gọi API / dịch vụ / thư viện mới, hoặc khi tool cần công thức, ngưỡng, cách phân loại, quy định chuyên môn của ngành người dùng. Tra tài liệu chính thức, xác nhận với người dùng, ghi nguồn — không bịa API hay công thức. Use before integrating any external API/library or implementing domain formulas."
---

# NGHIÊN CỨU TRƯỚC KHI XÂY TOOL

AI hay "nhớ nhầm" địa chỉ API, tham số, phiên bản thư viện và công thức chuyên môn. Skill này buộc tra nguồn và xác nhận **trước** khi viết code.

## 1. API / dịch vụ / thư viện

1. **Tìm tài liệu chính thức**: trang docs của nhà cung cấp; thư viện Python thì trang PyPI + docs của thư viện. Không dựa vào trí nhớ hay bài blog.
2. **Ghi lại đủ 6 điều** trước khi viết service:
   - Link tài liệu.
   - Địa chỉ gọi (endpoint) + phương thức (GET/POST...).
   - Cách xác thực: gửi khoá ở header nào, tên khoá đặt là gì (`TEN_KEY`).
   - Dữ liệu gửi đi / trả về: định dạng, giới hạn kích thước.
   - Giá và giới hạn số lần gọi.
   - Trả kết quả ngay hay trả job id phải hỏi lại → nếu job id, làm theo mục "Tác vụ chạy lâu" trong `AGENTS.md`.
3. **Phiên bản thư viện**: `uv add "<ten-thu-vien>"` tự chọn bản mới nhất và ghi khoảng theo bản lớn (vd `>=1.50,<2`) vào `pyproject.toml`. Tài liệu chỉ đúng với bản cũ hơn → `uv add "<ten>>=X,<Y"`. Xem bản mới nhất của thư viện đã cài: `uv tree --outdated --depth 1`.
4. **Không tra web được** (công cụ AI không có quyền tìm kiếm) → xin người dùng link tài liệu, bằng lời thường. Không có tài liệu → viết theo API giả định và ghi rõ như `AGENTS.md` mục 3.
5. **Có khoá rồi** → (API trả phí: hỏi người dùng trước) gọi thử **một lần nhỏ và rẻ nhất** (vd 1 mục, 1 câu ngắn) để chắc địa chỉ, xác thực, dữ liệu trả về đúng như tài liệu, rồi mới viết toàn bộ. Không in khoá ra màn hình.
6. **Ghi vào `contexts/features/project_overview.md`** (mục "Dịch vụ / API"): link tài liệu, tên key, **nơi lấy key + các bước bấm**. Các bước đó dùng luôn cho `help_text` của `require_config()`.

## 2. Kiến thức chuyên môn (công thức, ngưỡng, phân loại, quy định)

Người dùng là chuyên gia trong ngành của họ; AI thì không. Sai công thức nguy hiểm hơn lỗi giao diện vì **không ai nhìn thấy**.

1. **Không tự nghĩ ra** công thức, ngưỡng, bảng phân loại. Thứ tự ưu tiên nguồn:
   1. Tài liệu / quy trình người dùng cung cấp (quy định nội bộ của họ).
   2. Văn bản của cơ quan nhà nước, tổ chức / hiệp hội chuyên ngành.
   3. Tài liệu học thuật, sách chuyên ngành.
2. **Có nhiều phiên bản** (tiêu chuẩn khác nhau theo quốc gia, năm, đơn vị đo) → hỏi người dùng dùng bản nào.
3. **Xác nhận với người dùng trước khi dùng**: viết lại công thức bằng lời thường + **một ví dụ tính tay** (vd "dòng 1: A = 10, B = 4 → kết quả 2,5"), chờ họ đồng ý.
4. **Ghi nguồn**: comment ngay trên hàm trong `src/services/` (`# Nguồn: <tên tài liệu>, <năm>, <link>`) và trong `project_overview.md`.
5. **Đặt hằng số có tên** ở đầu file service (vd `NGUONG_CANH_BAO = 7.0`), không rải số trong code → dễ sửa khi quy định đổi.
6. **Trên giao diện**: ghi cách tính / nguồn bằng `st.caption(...)` hoặc `help=` của widget. Kết quả dùng để ra quyết định quan trọng → thêm dòng: "Kết quả chỉ để tham khảo, không thay thế đánh giá của chuyên gia."

## 3. Báo lại cho người dùng

- Đã xác nhận điều gì, từ nguồn nào (kèm link).
- Điều gì còn là **giả định** và cần họ kiểm tra lại.
