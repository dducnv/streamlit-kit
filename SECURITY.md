# Chính sách bảo mật / Security policy

**Tiếng Việt** | [English](#english)

## Báo lỗ hổng

Phát hiện lỗ hổng trong khung (script, quy tắc cho AI, cấu hình mặc định...)? **Đừng mở issue công khai.**
Báo riêng qua GitHub: tab **Security** → **Report a vulnerability**
(https://github.com/dducnv/streamlit-kit/security/advisories/new).

Nêu rõ: lỗ hổng ở file nào, cách tái hiện, ảnh hưởng. Bạn sẽ nhận phản hồi trong vòng 7 ngày.

## Phạm vi

- **Trong phạm vi:** mã và quy tắc của khung trên nhánh `stable` (bản các tool nhận cập nhật) và `main`.
- **Ngoài phạm vi:** tool do người dùng tự làm từ khung (mỗi tool là một repo riêng do chủ tool quản lý), và lỗ hổng của thư viện bên thứ ba (báo cho dự án đó; khung tự nhận bản vá qua Dependabot).

## Bảo vệ có sẵn

- Khoá truy cập (API key) lưu trong `config/.env`, không lên Git; AI bị chặn đọc file này (`.claude/settings.json`).
- `scripts/check.py` soát lỗi bảo mật hay gặp trước mỗi lần bàn giao và trên GitHub Actions.
- Repo khung bật quét khoá bị lộ (chặn ngay khi đẩy lên), cảnh báo thư viện có lỗ hổng, quét mã CodeQL.

---

<a id="english"></a>
## English

**Reporting a vulnerability:** please do **not** open a public issue. Report privately via the **Security** tab → **Report a vulnerability** (https://github.com/dducnv/streamlit-kit/security/advisories/new). Include the affected file, steps to reproduce and impact. You will get a response within 7 days.

**Scope:** the kit's code and agent rules on the `stable` and `main` branches. Tools that users build from the kit are separate repositories owned by their creators. Vulnerabilities in third-party libraries should be reported upstream; the kit picks up fixes through Dependabot.
