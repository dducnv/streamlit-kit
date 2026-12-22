---
name: maintaining-tool
description: "Bác sĩ tool: khám và bảo trì tool đã làm xong. Dùng khi người dùng nói tool bị lỗi / chạy sai / lâu không dùng / muốn kiểm tra sức khoẻ tool — hỏi 1 câu có muốn khám không (lợi ích: bắt lỗi trước khi hỏng), đồng ý mới chạy. Chạy scripts/doctor.py, cập nhật thư viện và tên model AI an toàn (có kiểm tra, hỏng thì quay lại), báo bằng lời thường. Use to health-check and maintain an existing tool."
---

# BÁC SĨ TOOL — KHÁM & BẢO TRÌ

Tool làm hôm nay sẽ hỏng dần: thư viện đổi, dịch vụ bỏ model AI cũ, API đổi địa chỉ. Người dùng không tự phát hiện được cho tới khi tool báo lỗi giữa lúc cần dùng. Skill này khám định kỳ và sửa trước.

## 1. Khám

Chạy `<python của .venv> scripts/doctor.py`. Script chỉ xem, không sửa; in 5 mục và ghi một dòng vào `contexts/features/health_log.md`.

## 2. Xử lý từng mục

| Mục | Làm gì |
|---|---|
| `check.py` không đạt | Sửa như lỗi bình thường (skill `systematic-debugging` nếu có). Không đạt vì script xác thực → so lại phép tính, **không** sửa đáp án cho khớp |
| Thư viện có bản mới **trong khoảng** | Tự cập nhật (an toàn vì có kiểm tra + quay lại được): `uv lock --upgrade` → `uv sync` → `check.py`. Đạt → lưu phiên bản "Cập nhật thư viện". Hỏng → `git checkout -- pyproject.toml uv.lock requirements.txt` + `uv sync`, ghi lại thư viện gây lỗi |
| Thư viện có **bản lớn** mới | Có cả ở danh sách "trong khoảng" → được nâng cùng lượt trên, nhưng đọc ghi chú phát hành (release notes) và thử kỹ luồng chính. Chỉ có ở danh sách bản lớn (ngoài khoảng) → không tự nâng; đáng nâng thì báo người dùng 1 câu + hỏi |
| Khung có bản mới | Làm theo skill `updating-from-base` |
| Model AI / API trong code | Tra **tài liệu chính thức** của dịch vụ (skill `researching-before-building`): model còn dùng được không, có ngày ngừng không. Sắp / đã ngừng → đổi sang model dịch vụ khuyên dùng thay thế, cập nhật giá trong code, chạy lại xác thực. Giá mới khác nhiều → **báo người dùng trước khi đổi** |
| Nguồn tài liệu quá hạn xem lại | Tra xem tổ chức ban hành có bản mới không (skill `researching-before-building` mục 3). Có thay đổi số → gửi người dùng duyệt trước khi đổi; không đổi → cập nhật `review_before` |
| Xác thực kết quả cũ / chưa có | Chưa có → viết theo skill `verifying-tool-results`. Cũ hơn 90 ngày → chạy lại `check.py` là đủ (script xác thực tự ghi lại ngày) |

Không chắc một thay đổi có an toàn không → hỏi người dùng, đừng đoán.

## 3. Báo người dùng

Ngắn, lời thường, không dán kết quả script:
- "Tool vẫn chạy tốt. Đã cập nhật 3 thư viện, kiểm tra lại đều đạt, đã lưu phiên bản."
- Việc cần họ quyết: "Dịch vụ OpenAI sẽ ngừng model đang dùng vào tháng 3. Mình đổi sang model mới, giá rẻ hơn khoảng 20%. Đồng ý không?"
- Ghi mục mới vào `contexts/features/feature_log.md` nếu đã sửa code / thư viện.

## 4. Khám tự động (tuỳ chọn)

- Tool đã đưa lên GitHub → có thể đề xuất: "GitHub tự khám mỗi tháng, hỏng thì gửi email cho bạn — bật không?". Đồng ý → `gh variable set HEALTH_CHECK --body on` (không có `gh` thì hướng dẫn: Settings → Secrets and variables → Actions → Variables → `HEALTH_CHECK` = `on`). Job `health` trong `check.yml` thử nâng thư viện ngày 1 hằng tháng; thất bại → mở tool, nhờ AI "khám tool".
- Không tự đặt lịch chạy trên máy người dùng (Task Scheduler, cron) — đó là đổi cấu hình hệ thống, phải hỏi trước.
