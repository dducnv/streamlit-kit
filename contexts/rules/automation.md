# GỬI THÔNG BÁO & TỰ CHẠY THEO GIỜ (DÀNH CHO AI)

Chỉ làm khi người dùng **đã đồng ý** (AGENTS.md mục 4). Gửi tin cho người khác / chạy khi không ai bấm là việc
"đi ra ngoài": luôn xác nhận với người dùng **gửi cho ai, nội dung gì, bao lâu một lần** trước khi bật.

## 1. Gửi thông báo — `src/utils/notify.py`

| Kênh | Khi nào | Lấy khoá (ghi vào `help_text` của `require_config`) |
|---|---|---|
| Telegram `send_telegram(tin, file)` | Báo nội bộ, miễn phí, dễ nhất | Mở Telegram → tìm **@BotFather** → `/newbot` → đặt tên → nhận **token** (`TELEGRAM_BOT_TOKEN`). Thêm bot vào nhóm (hoặc nhắn bot một câu) → mở `https://api.telegram.org/bot<token>/getUpdates` → số ở `"chat":{"id": ...}` là `TELEGRAM_CHAT_ID` |
| Email `send_email(người_nhận, tiêu_đề, nội_dung, file)` | Gửi báo cáo kèm file | Gmail: bật Xác minh 2 bước → tạo **mật khẩu ứng dụng** tại https://myaccount.google.com/apppasswords. `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`, `SMTP_USER` = địa chỉ Gmail, `SMTP_PASSWORD` = mật khẩu ứng dụng. Email công ty: hỏi bộ phận IT thông số SMTP |
| Webhook `send_webhook(tin)` | Nhóm dùng Slack / Google Chat | Slack: Incoming Webhooks; Google Chat: Cài đặt không gian → Ứng dụng & tích hợp → Webhook. Địa chỉ → `WEBHOOK_URL`. Microsoft Teams cần định dạng tin riêng — đọc tài liệu trước |
| Zalo | Người dùng nhất định cần Zalo | Cần **Zalo Official Account** đã xác thực doanh nghiệp, tin ZNS tính phí — đọc tài liệu Zalo cho nhà phát triển, hỏi người dùng đã có OA chưa. Báo nội bộ → gợi ý Telegram / email cho đơn giản |

- Khoá đặt trong `config/.env.example` (để trống) + `require_config(...)` như mọi khoá khác. Thử gửi **một tin cho chính người dùng** trước.
- Gửi bằng nút bấm, có bước xem trước nội dung + danh sách người nhận. Tối đa 50 người nhận mỗi lần (chống bị coi là thư rác); gửi khách hàng hàng loạt → hỏi người dùng có sự đồng ý của người nhận chưa.
- Nội dung có dữ liệu cá nhân → chỉ gửi cho người được phép xem (security_rules.md mục 5).

## 2. Tự chạy theo giờ — `src/jobs/` + `scripts/run_job.py`

1. Viết việc ở `src/jobs/<ten>.py` (thêm `src/jobs/__init__.py` nếu chưa có): hàm `run()` gọi service, trả về một câu tóm tắt; lỗi dễ hiểu → `raise ValueError(...)`. Không dùng widget Streamlit. Chạy thử: `<python> scripts/run_job.py <ten>`.
2. Màn hình: `job_panel("<ten>", "Tên dễ hiểu")` (`src/utils/jobs.py`) hiện lần chạy gần nhất + nút **Chạy ngay**.
3. Báo khi lỗi (đề xuất): `JOB_ALERT=telegram` | `webhook` | `email:<địa chỉ>`.
4. Hẹn giờ — hỏi người dùng tool chạy ở đâu:

| Chạy ở | Cách hẹn giờ | Lưu ý |
|---|---|---|
| **Máy chủ Coolify** (khuyên dùng: luôn bật) | Ứng dụng → **Scheduled Tasks** → Add: Command `python scripts/run_job.py <ten>`, Frequency dạng cron (vd `0 8 * * *` = 8h sáng mỗi ngày) | Giờ theo múi giờ máy chủ — hỏi người quản lý / kiểm tra cài đặt múi giờ trên Coolify |
| **Máy người dùng** | Đổi cấu hình hệ thống → **hỏi trước**. Windows: `schtasks /Create /SC DAILY /ST 08:00 /TN "<tên tool> - <ten>" /TR "\"<thư mục>\.venv\Scripts\python.exe\" \"<thư mục>\scripts\run_job.py\" <ten>"`. macOS: `crontab -e`, thêm `0 8 * * * cd "<thư mục>" && .venv/bin/python scripts/run_job.py <ten>` | Máy phải đang bật. macOS chặn cron đọc Desktop / Documents → để tool ở thư mục khác hoặc cấp quyền Full Disk Access cho cron. Gỡ lịch: `schtasks /Delete /TN ...` / xoá dòng trong crontab |

- Ghi vào `project_overview.md`: việc nào, chạy lúc nào, ở đâu, báo lỗi cho ai.
- Kết quả việc định kỳ lưu trong `outputs/` (máy chủ: Persistent Storage), đặt tên theo ngày.
