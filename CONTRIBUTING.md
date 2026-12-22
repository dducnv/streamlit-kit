# Đóng góp cho Streamlit Kit

**Tiếng Việt** | [English](#english)

Cảm ơn bạn muốn đóng góp! Không cần là lập trình viên — báo lỗi, kể cách bạn dùng khung, góp ý câu chữ cho người mới cũng rất quý.

## Không biết code? Vẫn giúp được

- **Báo lỗi / khó hiểu:** mở [issue mới](https://github.com/dducnv/streamlit-kit/issues/new/choose) → chọn mẫu, điền theo từng ô.
- **Khoe tool bạn làm, hỏi đáp:** vào [Discussions](https://github.com/dducnv/streamlit-kit/discussions). Tool thật của bạn là ví dụ tốt nhất cho người đến sau.
- **Góp ý website / hướng dẫn:** câu nào khó hiểu, bước nào bị kẹt — mở issue mẫu "Đề xuất ý tưởng".

## Gửi thay đổi (Pull Request)

1. **Fork** repo, tạo nhánh từ **`main`** (không phải `stable`).
2. Sửa, rồi chạy kiểm tra (chi tiết: mục "DÀNH CHO NGƯỜI BẢO TRÌ KHUNG" trong README):
   ```bash
   uv sync
   .venv/bin/python scripts/bootstrap.py
   .venv/bin/python scripts/check.py      # Windows: .venv\Scripts\python.exe scripts\check.py
   ```
3. Mở Pull Request vào nhánh **`main`**. Gửi nhầm vào `stable` cũng không sao — bot tự chuyển sang `main`.
4. GitHub Actions chạy kiểm tra (lần đầu đóng góp cần người bảo trì bấm duyệt). Đạt và được duyệt thì gộp; khung tự phát hành sang `stable` cho mọi tool.

### Nguyên tắc

- **Người dùng cuối không biết code.** Chữ trên tool, thông báo lỗi, hướng dẫn: lời thường, ngắn, không thuật ngữ.
- **Quy tắc cho AI** (`AGENTS.md`, `contexts/`, `.agents/skills/`) viết bằng tiếng Việt. Sửa skill ở `.agents/skills/` rồi chạy `scripts/bootstrap.py` (bản ở `.claude/skills/` tự chép theo).
- **Thư viện:** thêm bằng `uv add`, không sửa tay `uv.lock` / `requirements.txt`.
- **Script trong `scripts/`** chỉ dùng thư viện chuẩn của Python (chạy được cả khi chưa có `.venv`).
- **Thay đổi ảnh hưởng tool đang dùng** (đổi tên file, đổi quy tắc): ghi một mục vào cuối `contexts/base_changelog.md` để AI của các tool báo cho người dùng khi cập nhật.
- Mỗi Pull Request làm một việc; mô tả **vì sao** cần thay đổi.

## Việc dễ để bắt đầu

Xem các issue gắn nhãn [`good first issue`](https://github.com/dducnv/streamlit-kit/labels/good%20first%20issue).

## Website

Website (https://dducnv.github.io/streamlit-kit/) nằm ở nhánh `gh-pages`: sửa `_pages/<ngôn ngữ>/*.html`, chạy `python3 _build.py`, gửi Pull Request vào `gh-pages`. Thêm ngôn ngữ mới: xem `README.md` của nhánh đó.

## Báo lỗ hổng bảo mật

Không mở issue công khai — xem [SECURITY.md](SECURITY.md).

---

<a id="english"></a>
## English

Thanks for helping! You don't need to be a developer: bug reports, stories of how you used the kit and wording fixes for beginners are all valuable.

- **Bugs / confusing parts:** open an [issue](https://github.com/dducnv/streamlit-kit/issues/new/choose) and fill in the template.
- **Show your tool, ask questions:** use [Discussions](https://github.com/dducnv/streamlit-kit/discussions).
- **Pull requests:** fork, branch from **`main`** (not `stable`), run `uv sync`, `scripts/bootstrap.py` and `scripts/check.py`, then open the PR against **`main`** (a bot retargets PRs opened against `stable`). CI runs on every PR; first-time contributors need a maintainer to approve the run.
- **Guidelines:** end users can't code, so UI text and messages must be plain and short. Agent rules (`AGENTS.md`, `contexts/`, skills) are written in Vietnamese — English PRs are welcome and the maintainer can help translate. Add libraries with `uv add`; scripts in `scripts/` use only the Python standard library; note user-facing kit changes at the end of `contexts/base_changelog.md`.
- **Website:** lives on the `gh-pages` branch (`_pages/<lang>/*.html`, then `python3 _build.py`). New translations are very welcome.
- **Security issues:** see [SECURITY.md](SECURITY.md), don't open a public issue.
