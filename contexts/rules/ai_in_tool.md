# TÍNH NĂNG AI BÊN TRONG TOOL (DÀNH CHO AI)

Đọc khi tool cần AI làm việc **bên trong** (tóm tắt, phân loại, viết nội dung, trích thông tin...).
Hạn mức chi phí, ẩn danh, AI trên máy là **đề xuất** (AGENTS.md mục 4): hỏi 1 câu kèm lợi ích, đồng ý mới làm.

## 1. Gọi AI qua `ask_ai()` — không gọi thẳng API

```python
from src.utils.ai_client import ask_ai
PRICE = (0.15, 0.60)  # USD / 1 triệu token vào, ra — nguồn: <link trang giá>, tra ngày <YYYY-MM-DD>
answer = ask_ai(prompt, system="...", model="<tên model>", price_per_million=PRICE)  # bật đăng nhập: thêm user=current_user_name()
```

`ask_ai()` lo sẵn: **hạn mức chi phí mỗi ngày** (`AI_DAILY_LIMIT_USD`, mặc định 2 USD, cộng cả tool), sổ chi tiêu
`outputs/ai_usage/`, lời báo lỗi dễ hiểu (sai khoá, model bị ngừng, hết tiền, mất mạng), `timeout`.
- Gọi trong `src/services/`, màn hình bắt `ValueError` → `st.error(...)`. Đặt `ai_usage_caption()` (trong `src/utils/ai_budget.py`) dưới nút gọi AI.
- **Tên model và giá**: tra tài liệu chính thức (skill `researching-before-building`), ghi nguồn + ngày cạnh hằng số. Không đoán.
- Dịch vụ dùng API kiểu "OpenAI-compatible" (`POST /chat/completions`): đặt `AI_BASE_URL` theo tài liệu dịch vụ. Dịch vụ không hỗ trợ kiểu này → viết service riêng, nhưng **vẫn** gọi `check_budget()` trước và `record_usage()` sau (`src/utils/ai_budget.py`).
- Cấu hình: thêm vào `config/.env.example` `AI_BASE_URL=`, `AI_API_KEY=` (để trống), `AI_DAILY_LIMIT_USD=2` (0 = không giới hạn). Màn hình gọi `require_config("AI_API_KEY", labels=..., help_text=...)` (AI trên máy thì không cần khoá).
- Chỉ gọi AI khi người dùng **bấm nút**. Kết quả tốn tiền → lưu vào session state / `outputs/` để không gọi lại khi trang tải lại.
- Cần kết quả có cấu trúc (bảng, nhãn) → yêu cầu AI trả JSON, đọc bằng `json.loads` trong `try`, sai dạng thì báo lỗi dễ hiểu.
- Một lần gọi có thể vượt hạn mức một chút (hạn mức được kiểm tra **trước** mỗi lần gọi).

## 2. Dữ liệu nhạy cảm → ẩn danh, hoặc AI chạy ngay trên máy

Trước khi gửi dữ liệu về con người ra dịch vụ AI bên ngoài:
1. **Hỏi người dùng có đồng ý không** (security_rules.md mục 5). Ghi kết quả vào `project_overview.md`.
2. Chỉ gửi cột cần thiết; ẩn danh bằng `anonymize()` / `anonymize_table()` trong `src/utils/privacy.py` (che email, SĐT, số giấy tờ; bỏ cột tên).
3. Dữ liệu quá nhạy cảm (lương, hồ sơ nhân sự, bệnh án) → đề xuất **AI chạy ngay trên máy** bằng Ollama: dữ liệu không rời máy, không tốn phí, nhưng chậm hơn và kém hơn AI lớn.

**Cài Ollama** (phần mềm lên máy → **hỏi người dùng trước**):
- Tải tại https://ollama.com/download, cài như phần mềm thường. Chọn model tại https://ollama.com/library theo RAM của máy (máy 8 GB: model khoảng 3–8B tham số); tải bằng `ollama pull <tên>`.
- Đặt `AI_BASE_URL=http://localhost:11434/v1` (lưu bằng `scripts/save_key.py`), `AI_API_KEY` để trống. `ask_ai()` tự nhận ra AI trên máy (không tính phí, không cần giá).
- Kiểm tra lại địa chỉ API trong tài liệu Ollama trước khi dùng (skill `researching-before-building`).
- Trên máy chủ: chạy Ollama thành một dịch vụ riêng (Coolify có mẫu sẵn), đặt `AI_BASE_URL=http://<tên dịch vụ>:11434/v1`. Máy chủ cần đủ RAM / GPU — hỏi người quản lý.

## 3. Báo người dùng

- Tool tốn bao nhiêu mỗi lần dùng (ước tính từ giá + độ dài dữ liệu), hạn mức đang đặt, cách đổi hạn mức (nhờ AI / người quản lý đổi `AI_DAILY_LIMIT_USD`).
- AI có thể sai: với kết quả quan trọng (số liệu, phân loại), hiện kèm dữ liệu gốc để người dùng soát lại.
