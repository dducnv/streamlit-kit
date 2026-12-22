# QUY TẮC BẢO MẬT & DỮ LIỆU (SECURITY RULES)

File này quy định các tiêu chuẩn bảo mật cho tool. Mọi AI Agent và Developer đều phải tuân thủ.

## 1. Quản lý API Key & Bí mật
- **Không bao giờ** viết thẳng API key, mật khẩu, token, thông tin đăng nhập database trong file `.py`. `scripts/check.py` báo lỗi khi thấy chuỗi giống API key trong code.
- **Trên máy**: giá trị thật nằm trong `config/.env` (đã chặn trong `.gitignore`, không lên Git). Người dùng **không cần tự mở file này**: màn hình gọi `require_config(...)` sẽ hiện ô cho họ dán khoá và tự lưu vào đó.
- **File mẫu `config/.env.example`**: chỉ chứa TÊN biến, **để trống giá trị** (`TEN_KEY=`). Không ghi giá trị mẫu kiểu `YOUR_API_KEY_HERE`: giá trị mẫu bị chép sang `.env` và tool sẽ tưởng đã có key.
- **Đọc key qua `get_config("TEN_KEY")`** trong `config/settings.py`. Màn hình cần key gọi `require_config("TEN_KEY", ...)` trong `src/utils/ui.py` trước khi dùng.
- **Xác thực API**: Đọc tài liệu API để biết cách xác thực (Bearer Token, API key header...). Chỉ hỏi người dùng khi tài liệu không nói rõ.
- Không in API key ra giao diện, log hay thông báo lỗi. Người dùng dán khoá vào khung chat → lưu bằng `scripts/save_key.py TEN_KEY "<khoá>"`, không nhắc lại khoá.
- **AI không đọc `config/.env`** (khoá sẽ lọt vào nội dung chat). `.claude/settings.json` chặn sẵn việc đọc file này và các file đăng nhập (`*.pem`, `credentials*.json`...) cho Claude Code; công cụ AI khác tự tuân thủ quy tắc này.

## 2. Kiểm tra dữ liệu đầu vào
- Mọi dữ liệu do người dùng nhập qua `st.text_input`, `st.file_uploader` hoặc `st.text_area` đều phải được kiểm tra trước khi xử lý hoặc gửi tới API bên ngoài.
- `st.file_uploader` chỉ cho phép các đuôi file hợp lệ (ví dụ: `["csv", "xlsx"]`).

## 3. Gọi HTTP & SSL
- **Dùng thư viện `requests`** (đã có trong `pyproject.toml`) thay vì `urllib.request` để tránh lỗi chứng chỉ SSL (`SSL: CERTIFICATE_VERIFY_FAILED`) thường gặp trên macOS.
- **Luôn có `timeout`** (ví dụ `timeout=30`; tác vụ chạy lâu có thể lâu hơn) và truyền header xác thực theo tài liệu API.
- **Không tắt kiểm tra SSL** (`verify=False`). Gặp lỗi chứng chỉ trên mạng công ty: xem `contexts/rules/environment_setup.md`.

## 4. (Tuỳ chọn) Khi Đưa Tool Lên Máy Chủ Cho Nhiều Người Dùng (Coolify)
- Key đặt trong **Environment Variables** của ứng dụng trên Coolify (đọc qua `get_config`). Trên máy chủ, `require_config` không hiện ô nhập khoá mà báo nhờ người quản lý (vì file trong container mất khi deploy lại và mọi người dùng chung).
- Ai có link cũng dùng được tool (và tiêu tiền API) → **bắt buộc** bật đăng nhập trước khi chia sẻ link: `APP_AUTH=password` (mỗi người một tài khoản, có nhật ký — `contexts/rules/team_sharing.md`) hoặc HTTP Basic Authentication của Coolify + `APP_AUTH=proxy`. Xem `contexts/rules/deploy_coolify.md`.

## 5. Dữ liệu cá nhân / nhạy cảm
Ví dụ: họ tên, số điện thoại, địa chỉ, email, số giấy tờ tuỳ thân, và mọi dữ liệu người dùng coi là riêng tư.
- **Hỏi khi khởi tạo**: đầu vào là dữ liệu về con người mà chưa rõ có nhạy cảm không → hỏi người dùng. Ghi kết quả vào `project_overview.md`.
- **Không gửi ra ngoài khi chưa được đồng ý**: không gửi dữ liệu nhạy cảm tới API bên ngoài (kể cả dịch vụ AI) nếu người dùng chưa đồng ý rõ ràng. Nên ẩn danh hoá trước bằng `anonymize()` / `anonymize_table()` trong `src/utils/privacy.py` (bỏ cột tên, che SĐT, email, số giấy tờ) và chỉ gửi các cột thật sự cần. Quá nhạy cảm → AI chạy trên máy (`contexts/rules/ai_in_tool.md` mục 2).
- **Không lưu thừa**: xử lý file tải lên trong bộ nhớ; chỉ ghi ra `outputs/` khi tính năng cần, và đặt tên file theo phiên để người dùng khác không mở được nhầm.
- **Không để lộ**: không in nội dung dữ liệu ra log / terminal; thông báo lỗi chỉ nói lỗi gì, không kèm dữ liệu.
- **Không đưa lên Git**: dữ liệu thật không đặt trong `data/` (chỉ dữ liệu mẫu đã ẩn danh). Cần thì thêm tên file vào `.gitignore`.
- **Đưa lên máy chủ**: tool xử lý dữ liệu nhạy cảm **bắt buộc** đặt mật khẩu trước khi chia sẻ link.

## 6. Thu thập dữ liệu từ web
- Ưu tiên API chính thức hoặc tính năng xuất dữ liệu của trang. Chỉ đọc trang web khi không có cách đó.
- Tôn trọng điều khoản sử dụng và `robots.txt` của trang; không vượt đăng nhập, captcha hay giới hạn truy cập.
- Luôn có `timeout`, nghỉ giữa các lần gọi (ví dụ 1–2 giây), giới hạn số trang mỗi lần chạy; gửi `User-Agent` chung chung, không chứa thông tin cá nhân.
- Không thu thập thông tin cá nhân nếu tool không thật sự cần.
