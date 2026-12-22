---
name: updating-from-base
description: "Dùng khi tạo tool mới từ khung (tách khỏi repo khung gốc), đầu mỗi phiên để kiểm tra khung có bản mới, hoặc khi người dùng muốn cập nhật khung. Chạy scripts/update_base.py, gộp bản mới, xử lý xung đột. Use to link a tool to its base template and pull base updates."
---

# CẬP NHẬT TOOL THEO KHUNG GỐC

Tool giữ remote `base` (= repo khung, chỉ tải về, không đẩy lên được) để nhận bản mới của quy tắc, skill, script — từ nhánh `stable` (chỉ gồm bản đã qua kiểm tra).
`PY` = Python của `.venv`; chưa có `.venv` thì dùng Python bất kỳ ≥ 3.10 (script chỉ cần thư viện chuẩn).

## 1. Lần đầu tạo tool
`PY scripts/update_base.py --init` → đổi `origin` (khung) thành `base`, chặn đẩy lên khung.
- Tải bằng ZIP: script tự tạo Git và nối lịch sử. `git status` hiện file quy tắc (AGENTS.md, scripts/...) bị đổi → `git checkout -- <file đó>` để lấy bản khung mới nhất; rồi commit "Tạo tool".
- Máy chưa có Git → bỏ qua; nói người dùng: "tool sẽ không tự nhận bản cập nhật khung" (cài Git: hỏi trước).
- Người dùng muốn lưu tool lên repo riêng → `git remote add origin <link>` (khi họ đồng ý).
- **Không** chạy `--init` trong chính repo khung.

## 2. Đầu mỗi phiên
`PY scripts/update_base.py` → `[CÓ CẬP NHẬT]` → cập nhật luôn (mục 3), **không cần hỏi**.
- `[DỪNG]` có thay đổi chưa lưu → tự lưu (`git add -A` + `git commit -m "Lưu trước khi cập nhật khung"`, chỉ trên máy) rồi làm mục 3.
- Mất mạng / `[BỎ QUA]` → làm việc bình thường, không nhắc.

## 3. Cập nhật
`PY scripts/update_base.py --apply`
- `[OK]` → script đã chạy `bootstrap.py`. Script báo thư viện / bản Python đổi → `uv sync`. Chạy `scripts/check.py`; lỗi do bản mới → sửa; không sửa được → `git reset --hard ORIG_HEAD` (huỷ lần cập nhật) và báo người dùng.
- **Lần đầu nhận bản khung dùng uv** (trước đó tool chưa có `pyproject.toml`, thư viện ghi tay trong `requirements.txt`): TRƯỚC khi chạy `check.py`, so `requirements.txt` cũ của tool (`git show ORIG_HEAD:requirements.txt`) với `pyproject.toml`; thư viện riêng của tool → `uv add "ten>=X,<Y"` (giữ khoảng cũ), rồi `uv sync`. Nếu không, `check.py` tạo lại `requirements.txt` từ `uv.lock` và thư viện riêng bị mất.
- `[XUNG ĐỘT]` → sửa từng file theo bảng, rồi `git add <file>` + `git commit --no-edit`, rồi làm như `[OK]`. Không chắc → `git merge --abort`, báo người dùng.

| File | Giữ bản |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, `contexts/rules/`, `contexts/base_changelog.md`, `.agents/skills/`, `.claude/skills/`, `.claude/settings.json`, `.python-version`, `scripts/` (trừ `scripts/verify_*.py`), `src/utils/` (trừ `state_manager.py`), `src/auth/`, `config/settings.py`, `run.bat`, `run.sh`, `.github/`, `Dockerfile`, `.dockerignore`, `.gitignore`, `README.md`, `README.en.md`, `LICENSE`, `SETUP-GUIDE.md` | **Khung** — rồi thêm lại phần riêng của tool nếu có (gói `apt-get` trong Dockerfile, dòng `.gitignore`, hàm hoặc bản dịch `TEXTS` tự thêm vào `ui.py`, quyền tự thêm vào `.claude/settings.json`...) |
| `app.py`, `scripts/verify_*.py`, `src/pages/`, `src/components/`, `src/services/`, `src/utils/state_manager.py`, `contexts/features/`, `data/`, `pyproject.toml`, `config/.env.example`, `.streamlit/config.toml` | **Tool** — rồi thêm phần mới của khung (thư viện mới / khoảng phiên bản mới trong `pyproject.toml`, key mới, ô mới trong mẫu `project_overview.md`, dòng mới khung thêm vào `app.py` như `require_login()`, `show_verification()`, `admin_pages()`...) |
| `uv.lock`, `requirements.txt` | **Tạo lại**: `git checkout --ours uv.lock requirements.txt`, sửa xong `pyproject.toml` thì `uv lock` + `uv sync`; `scripts/check.py` tự tạo lại `requirements.txt` |
| `.github/dependabot.yml`, `.github/social-preview/`, `.github/ISSUE_TEMPLATE/`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/pr-base.yml`, `SECURITY.md`, `CONTRIBUTING.md`, `install.sh`, `install.ps1`, `evals/`, `.claude-plugin/`, `plugins/` | **Xoá** (`git rm`) — chỉ dùng ở repo khung |

## 4. Tool tạo theo cách cũ (`[CẬP NHẬT THỦ CÔNG]`: lịch sử không nối với khung)
1. `git checkout base/stable -- <các file "Khung" trong bảng>`; xem `git diff --cached`, thêm lại phần riêng của tool.
2. So `pyproject.toml`, `config/.env.example` với `git show base/stable:<file>`, thêm dòng mới; `uv lock` + `uv sync`. Tool cũ còn `requirements.txt` viết tay → chuyển các thư viện riêng của tool sang `uv add`.
3. `scripts/check.py` đạt → commit "Cập nhật khung".
4. Nối lịch sử để lần sau cập nhật tự động: `git merge -s ours --allow-unrelated-histories --no-edit base/stable`.

## 5. Báo người dùng (1–2 dòng, không dùng từ git)
Đọc mục mới trong `contexts/base_changelog.md`, vd: "Khung vừa có bản mới (thêm ô nhập khoá ngay trên tool). Đã cập nhật, tool vẫn chạy bình thường."
