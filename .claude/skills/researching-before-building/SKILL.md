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
6. **Trên giao diện**: ghi cách tính / nguồn bằng `st.caption(...)` hoặc `help=` của widget. Kết quả dùng để ra quyết định quan trọng → đề xuất thêm dòng lưu ý "chỉ để tham khảo, không thay thế chuyên gia" (mục 3).

## 3. Lĩnh vực cần kiểm chứng (sức khoẻ, dinh dưỡng, thuốc, pháp luật, thuế, tài chính, an toàn...)

Số sai ở đây có thể gây hại thật (vd tool tính calo, tool cho người bệnh thận). **Không tự chọn nguồn, không tự quyết** — mọi thứ dưới đây là đề xuất, người dùng chọn.

**Bước 1 — hỏi nguồn** (một tin nhắn, trước khi viết công thức / ngưỡng nào):
> Tool này cần số liệu chuyên môn (vd nhu cầu calo, giới hạn đạm / kali / natri cho người bệnh thận). Bạn muốn lấy từ đâu?
> 1. **Bạn gửi tài liệu** (hướng dẫn của bác sĩ, bệnh viện, quy định nội bộ) — sát với trường hợp của bạn nhất.
> 2. **Mình tìm nguồn chính thống** rồi gửi bạn duyệt trước khi dùng.
> 3. Cả hai.

Chọn 2 → tìm cơ quan / tổ chức chuyên ngành (vd Bộ Y tế, Viện Dinh dưỡng Quốc gia, WHO; bệnh thận: KDIGO, National Kidney Foundation; thực phẩm: USDA FoodData Central), gửi lại **danh sách nguồn + con số sẽ dùng + ví dụ tính tay**, chờ đồng ý. Nguồn mâu thuẫn nhau → nêu khác biệt, để người dùng chọn. Không tra web được → xin người dùng tài liệu.

**Bước 2 — đề xuất lớp kiểm chứng** (liệt kê ngắn, người dùng chọn cái nào làm):

| Đề xuất | Lợi ích | Cách làm |
|---|---|---|
| Hiện nguồn ngay trên tool | Ai dùng cũng biết số lấy từ đâu, năm nào | Ghi `data/sources.json`, thêm `show_sources(...)` (`src/utils/trust.py`) vào `app.py` |
| Dòng lưu ý "chỉ để tham khảo, không thay thế bác sĩ / chuyên gia" (**khuyên dùng** với sức khoẻ, thuốc) | Người dùng không hiểu nhầm là lời khuyên cá nhân | `show_sources(disclaimer=...)` hoặc `st.caption` cạnh kết quả |
| Nhờ chuyên gia duyệt bảng số trước khi dùng | Có người chịu trách nhiệm chuyên môn | Xuất bảng ngưỡng / công thức ra file cho họ xem; ghi `reviewed_by`, `reviewed_on` trong `data/sources.json` |
| Phép thử bằng ví dụ có sẵn trong tài liệu nguồn | Chứng minh tool tính đúng như tài liệu | `scripts/verify_<ten>.py` (skill `verifying-tool-results`), ghi trang / mục của ví dụ trong tên phép thử |
| Cảnh báo khi số nhập / kết quả vượt ngưỡng an toàn | Bắt lỗi gõ nhầm và trường hợp nguy hiểm | Ngưỡng lấy từ nguồn đã duyệt, hiện `st.warning` |
| Hẹn ngày xem lại nguồn | Hướng dẫn chuyên môn được cập nhật vài năm một lần | `review_before` trong `data/sources.json`; `scripts/doctor.py` nhắc khi quá hạn |

Luôn giữ (không phải đề xuất): số chưa có nguồn được duyệt thì **không** đưa vào tool như số thật — để trống / ghi rõ "chưa kiểm chứng". Tool đi vào chẩn đoán, liều thuốc cho từng người → nói rõ rủi ro trong 1 câu và đề xuất chuyên gia duyệt; người dùng vẫn là người quyết định. Dữ liệu sức khoẻ là dữ liệu nhạy cảm → `security_rules.md` mục 5.

`data/sources.json` (lên Git):
```json
[{"title": "Tên tài liệu", "org": "Tổ chức ban hành", "year": 2020, "url": "https://...",
  "used_for": "Giới hạn kali, đạm", "reviewed_by": "", "reviewed_on": "", "review_before": "2027-12-31"}]
```

## 4. Báo lại cho người dùng

- Đã xác nhận điều gì, từ nguồn nào (kèm link).
- Điều gì còn là **giả định** và cần họ kiểm tra lại.
