# NHẬT KÝ THAY ĐỔI CỦA KHUNG (BASE CHANGELOG)

Chỉ người bảo trì khung ghi vào đây (mục mới ở **cuối** file). Tool **không** sửa file này.
AI đọc mục mới nhất để báo người dùng khi khung được cập nhật (skill `updating-from-base`).
Nhật ký của từng tool ghi ở `contexts/features/feature_log.md`.

---

## [2026-12-01] Khung tool trống (Starter Kit)

- Mục tiêu: Khung một-tool-mỗi-clone, chạy 1-click trên Windows/macOS, AI tự thiết lập môi trường, deploy lên Coolify nội bộ bằng `Dockerfile`.
- File chính: `app.py` (PAGES), `src/pages/home.py`, `config/settings.py`, `src/utils/state_manager.py`, `src/utils/ui.py`, `scripts/bootstrap.py`, `scripts/check.py`.
- Session state: chưa có.

## [2026-12-08] Khung dùng cho mọi lĩnh vực + nhập khoá ngay trên tool

- Mục tiêu: Bỏ phần nhắm riêng một nhóm người dùng; người dùng không cần biết `.env` (tool tự hiện ô nhập khoá); thêm quy tắc dữ liệu nhạy cảm, Excel, thu thập dữ liệu web; `check.py` soát quy tắc.
- File đã sửa: `AGENTS.md`, `README.md`, `SETUP-GUIDE.md`, `DEPLOY-COOLIFY.md`, `Dockerfile` (`APP_DEPLOYED=true`), `requirements.txt` (`openpyxl`), `app.py`, `src/pages/home.py`, `src/utils/ui.py` (`require_config` thay `missing_config_warning`), `config/settings.py` (`can_save_config`, `save_config`), `config/.env.example`, `config/README.md`, `scripts/check.py`, `contexts/rules/*.md`, `contexts/features/project_overview.md`, `data/README.md`.
- Session state mới: không có (ô nhập khoá dùng key widget `config_<TEN_KEY>`).
- Cấu hình cần có: không.

## [2026-12-08] Skill nghiên cứu & xác thực

- Mục tiêu: AI tra tài liệu chính thức / xác nhận công thức chuyên môn trước khi viết code, và chạy luồng chính với dữ liệu mẫu trước khi báo xong.
- File đã tạo/sửa: `.agents/skills/researching-before-building/SKILL.md`, `.agents/skills/verifying-tool-results/SKILL.md` (bản gốc), `.claude/skills/...` (bản chép), `scripts/bootstrap.py` (`sync_project_skills`), `.gitignore`, `AGENTS.md`, `README.md`, `contexts/rules/architecture_map.md`, `data/README.md`, `contexts/features/feature_log.md` (thêm dòng "Đã xác thực" vào mẫu).
- Session state mới: không có.
- Cấu hình cần có: không.
- Đã xác thực: chạy `sync_project_skills()` → `.claude/skills/` giống hệt `.agents/skills/`; chưa chạy `scripts/check.py` đầy đủ (máy thiếu ổ cứng).

## [2026-12-08] Tự tách repo khung + tự cập nhật khung; Coolify thành tuỳ chọn

- Mục tiêu: Clone về là AI tự tách tool khỏi repo khung (giữ remote `base`) và tự gộp bản mới của khung; Coolify chỉ là tuỳ chọn, người dùng không cần biết; bỏ ví dụ thuộc ngành cụ thể; AI giải thích ngắn gọn khi nói chuyện.
- File đã tạo/sửa: `scripts/update_base.py`, `.agents/skills/updating-from-base/SKILL.md` (+ bản chép `.claude/skills/`), `contexts/base_changelog.md` (tách khỏi `feature_log.md`), `contexts/rules/deploy_coolify.md` (chuyển từ `DEPLOY-COOLIFY.md`), `AGENTS.md`, `README.md`, `SETUP-GUIDE.md`, `config/README.md`, `contexts/rules/*.md`, `src/utils/ui.py`, `config/settings.py`, `Dockerfile`.
- Đã xác thực: chạy thử `update_base.py` trên repo giả — tách repo, chặn đẩy lên khung, kiểm tra / gộp cập nhật, dừng khi có thay đổi chưa lưu, báo xung đột, tải ZIP, tool tạo theo cách cũ: đều đúng. Chưa chạy `scripts/check.py` đầy đủ (máy thiếu ổ cứng).

## [2026-12-08] Nhánh stable + GitHub tự kiểm tra

- Mục tiêu: Tool chỉ nhận bản khung đã qua kiểm tra. Đẩy lên `main` → GitHub chạy `check.py` → đạt thì tự đưa sang `stable`; tool cập nhật từ `stable`.
- File đã tạo/sửa: `.github/workflows/check.yml`, `scripts/update_base.py` (nhánh `stable`, nhận cả địa chỉ SSH, clone 1 nhánh), `.agents/skills/updating-from-base/SKILL.md`, `README.md`, `AGENTS.md`, `contexts/rules/architecture_map.md`, `.dockerignore`.
- Đã xác thực: `update_base.py` trên repo giả — đẩy lên `main` thì tool không nhận, đưa sang `stable` thì nhận; clone từ `stable` tự đổi nhánh tool thành `main`; địa chỉ SSH / https / file đều nhận đúng. `scripts/check.py` đạt.

## [2026-12-08] Đổi tên khung: streamlit-structure → streamlit-kit

- Địa chỉ mới: `https://github.com/dducnv/streamlit-kit`. Tool tạo từ tên cũ vẫn cập nhật được: `update_base.py` tự nhận tên cũ và trỏ `base` về địa chỉ mới.
- File đã sửa: `scripts/update_base.py`, `.github/workflows/check.yml`, `README.md`, `SETUP-GUIDE.md`, `AGENTS.md`.
- Đã xác thực: clone thật từ GitHub bằng cả tên mới và tên cũ → tách repo và kiểm tra cập nhật đều đúng; `scripts/check.py` đạt.

## [2026-12-08] Rút gọn chuẩn code, nhường phần Streamlit cho skill

- `contexts/rules/coding_standards.md` chỉ còn quy tắc riêng của kit; cách dùng Streamlit theo skill `developing-with-streamlit` (bỏ phần trùng và phần mâu thuẫn, vd biểu đồ mặc định).

## [2026-12-08] Câu hỏi khởi tạo nhẹ hơn

- `AGENTS.md` mục 3: chỉ cần 3 điều cơ bản (tool giúp được gì, dữ liệu dùng, kết quả mong muốn); chưa có ý tưởng thì AI gợi ý 2–3 tool; dữ liệu nhạy cảm / dịch vụ chỉ hỏi khi liên quan; ưu tiên cách không cần API; làm bản đơn giản trước.
- `contexts/features/project_overview.md`: chia mục "Cơ bản" và "Tuỳ chọn". `README.md`: thêm câu mẫu cho người chưa có ý tưởng.

## [2026-12-08] Hỗ trợ nhiều ngôn ngữ

- AI trả lời bằng ngôn ngữ người dùng đang viết (mặc định tiếng Việt); chữ trên tool theo ngôn ngữ đó.
- `APP_LANG` (`vi` / `en`) trong `config/.env.example`; chữ có sẵn của kit lấy qua `text(...)` trong `src/utils/ui.py` (ngôn ngữ chưa có → tiếng Anh; thêm ngôn ngữ = thêm mục vào `TEXTS`).
- `README.md`: thêm "English quick start".
- Đã xác thực: ô nhập khoá + màn hình chính chạy đúng với `vi`, `en`, và `fr` (tự dùng tiếng Anh); `scripts/check.py` đạt.

## [2026-12-08] Sửa theo lần làm thử tool mẫu

- Làm thử tool "Tổng hợp Excel" từ đầu đến cuối (clone → tách repo → làm tool → check → xác thực) để tìm chỗ vướng.
- `AGENTS.md`: AI tự **lưu phiên bản (commit) trên máy** khi bàn giao — người dùng không biết commit nên trước đây cập nhật khung luôn bị dừng; cách xử lý Git chưa có tên người dùng. Lỗi gốc của thư viện phải bọc thành lời nhắn dễ hiểu.
- Skill `verifying-tool-results`: ví dụ `AppTest` tải file, chọn ô.
- `README.md`: sửa "5 bước" → "4 bước".

## [2026-12-08] Chạy thử run.bat / run.sh trên máy thật (Windows, macOS, Linux)

- GitHub Actions chạy đúng `run.bat` (Windows) và `run.sh` (macOS, Linux) ở chế độ chỉ kiểm tra (`TOOL_CHECK_ONLY=1`), 2 lần; hỏng thì không phát hành sang `stable`. Chỉ chạy ở repo khung.
- `run.bat`: `pushd` thay `cd /d` (chạy được khi thư mục ở ổ mạng); tạo `.venv` mới thì xoá dấu "đã cài thư viện" cũ. `run.sh`: tương tự.

## [2026-12-08] Rà lại skill

- `scripts/check.py` tự chạy mọi `scripts/verify_*.py` của tool → sửa làm hỏng phép tính bị phát hiện ngay.
- Skill `updating-from-base`: có thay đổi chưa lưu thì tự lưu rồi cập nhật (không hỏi); `scripts/verify_*.py` thuộc tool, không đè khi xung đột.
- Skill `researching-before-building`: API trả phí phải hỏi trước khi gọi thử.

## [2026-12-22] Quyền cho Claude Code, quay lại bản cũ, check.py bắt thêm lỗi

- `.claude/settings.json` (mới): cho sẵn các lệnh an toàn của khung (chạy `scripts/*.py` bằng Python của `.venv`, `pip install -r requirements.txt`, git đọc / add / commit) để người dùng không bị hỏi liên tục; **hỏi** trước `git push`, `git reset --hard`, `git clean`, `rm -rf`; **chặn** đọc `config/.env` và file đăng nhập. Mặc định tự nhận sửa file (`acceptEdits`).
- `scripts/save_key.py` (mới): ghi khoá vào `config/.env` khi người dùng dán khoá vào chat — AI không cần mở file đó.
- `scripts/restore_version.py` (mới) + `AGENTS.md` mục 8: liệt kê bản đã lưu, đưa phần của tool về bản cũ (giữ khung bản mới), lưu thành bản mới — không mất lịch sử. `README.md`: câu mẫu "quay lại bản trước".
- `scripts/code_rules.py` (mới), `scripts/check.py`: LỖI khi `requests` thiếu `timeout`, `file_uploader` thiếu `type`; CẢNH BÁO khi gọi `st.title()` thay `page_header()`, `st.exception()`, hoặc hiện nguyên văn lỗi gốc (`st.error(str(e))` khi bắt lỗi không phải `ValueError`).
- Đã xác thực: `check.py` đạt trên khung; luật mới bắt đúng 5/5 chỗ sai trong file thử, không báo nhầm chỗ viết đúng; `restore_version.py` và `save_key.py` thử trên bản sao; luật chặn đọc `config/.env` có hiệu lực cả với lệnh Bash (`grep`).

## [2026-12-22] Chuyển sang uv (Python 3.15) + Dependabot

- **uv quản lý thư viện và Python**: `pyproject.toml` (khoảng phiên bản), `uv.lock` (bản đã khoá), `.python-version` = 3.15. `requirements.txt` giờ **tự sinh** từ `uv.lock` (cho Dockerfile và cách cài dự phòng). Thêm thư viện: `uv add "ten"` (tự ghi khoảng theo bản lớn nhờ `add-bounds = "major"`).
- `run.bat` / `run.sh`: tự cài uv vào `~/.local/bin` (không cần admin, không sửa PATH) → `uv sync` tự tải đúng Python + thư viện, **không cần cài Python trước**. Không tải được uv → tự dùng cách cũ (Python có sẵn + pip). `.venv` cũ do pip tạo được uv tự tạo lại đúng bản.
- `scripts/uv_lock.py` (mới) + `scripts/check.py`: uv.lock phải khớp pyproject.toml, requirements.txt khớp uv.lock (trên máy tự sửa), Dockerfile cùng bản Python với `.python-version`.
- `.github/dependabot.yml` (mới, chỉ repo khung): mỗi tuần mở PR cập nhật thư viện, mỗi tháng cập nhật GitHub Actions. `scripts/update_base.py` tự xoá file này khỏi tool.
- `.github/workflows/check.yml`: dùng uv (`uv sync --locked`); chạy thử run.bat / run.sh với cả cách uv và cách dự phòng pip trên 3 hệ điều hành; bước phát hành tự tạo lại `requirements.txt` (PR của Dependabot chỉ sửa `uv.lock`).
- `Dockerfile`: `python:3.15-slim`. `AGENTS.md`, `environment_setup.md`, skill `updating-from-base` / `researching-before-building`, `README.md`, `.claude/settings.json`: đổi sang lệnh uv.
- Đã xác thực (macOS, máy sạch giả lập): run.sh cách uv lần 1 ~45 giây (tự cài uv + Python 3.15 + thư viện), lần 2 ~0,5 giây; cách dự phòng pip chạy 2 lần; chuyển `.venv` pip → uv và ngược lại; mọi thư viện cần biên dịch có bản dựng sẵn cho Python 3.15 trên Windows / Linux / macOS (đối chiếu uv.lock); `update_base.py --init` xoá dependabot.yml. **Chưa chạy thử run.bat trên Windows** — GitHub Actions sẽ chạy khi đẩy lên.

## [2026-12-22] README song ngữ

- `README.md` (tiếng Việt, bản chính): phần đầu viết lại — cách hoạt động, ví dụ tool, điểm khác biệt, bắt đầu nhanh, huy hiệu kiểm tra / giấy phép / Python; dòng chuyển ngôn ngữ.
- `README.en.md` (mới): bản tiếng Anh đầy đủ. Thêm ngôn ngữ khác: `README.<mã>.md` + thêm vào dòng chuyển ngôn ngữ.
- Gộp `LICENSE` (MIT, tạo trên GitHub ở nhánh `stable`) vào `main` để bước phát hành không bị từ chối.
- Mô tả repo (song ngữ) và topics trên GitHub.

## [2026-12-22] Python tối thiểu 3.11 (sửa Dependabot) + website hướng dẫn

- Streamlit, pandas, watchdog bản mới bỏ Python 3.10 → Dependabot không khoá được thư viện. Nâng `requires-python` lên `>=3.11` (`pyproject.toml`, `uv.lock` gọn lại), cách cài dự phòng trong `run.bat` / `run.sh` và `check.py` cũng đòi ≥ 3.11.
- Tool đang chạy: không cần làm gì (bản Python chính vẫn là 3.15 qua uv). Máy dùng cách cài dự phòng với Python 3.10 → cần cài Python 3.11 trở lên.
- README trỏ tới website hướng dẫn song ngữ (nhánh `gh-pages`, https://dducnv.github.io/streamlit-kit/). Ảnh social preview ở `.github/social-preview/` (chỉ dùng ở repo khung).
- Bảo mật repo khung: khoá nhánh `stable` / `main` (cấm xoá, cấm ghi đè lịch sử), bật cảnh báo thư viện có lỗ hổng, báo lỗ hổng riêng tư, quét mã CodeQL; người lạ gửi PR phải được duyệt mới chạy GitHub Actions. `SECURITY.md` (chỉ dùng ở repo khung).
- Đón người đóng góp: `CONTRIBUTING.md`, mẫu báo lỗi / đề xuất ý tưởng, mẫu Pull Request, bot tự chuyển PR gửi nhầm vào `stable` sang `main` (`pr-base.yml`), bật Discussions. Tất cả chỉ dùng ở repo khung.
- Bộ cài một dòng lệnh, không cần Git: `install.sh` (macOS / Linux, `curl ... | bash`) và `install.ps1` (Windows, `irm ... | iex`) — có Git thì clone, không thì tải bản nén; GitHub Actions chạy thử trên 3 hệ điều hành trước khi phát hành. `update_base.py` / `restore_version.py` báo lời thường khi máy không có lệnh git (trước đây lỗi kỹ thuật).

## [2026-12-22] Bộ bài thử đo quy tắc (`evals/`, chỉ ở repo khung)

- Mục tiêu: đo xem AGENTS.md + skill có thật sự giúp AI làm tool đúng hơn không. Cho AI làm 4 bài như người dùng thật (gộp Excel, đối chiếu công nợ, chấm công, phân loại phản hồi bằng AI), rồi chấm tự động: con số đúng với dữ liệu ẩn, file sai mẫu báo lỗi dễ hiểu, khoá API đúng cách, tuân thủ quy tắc khung. So sánh khung đầy đủ / bỏ quy tắc / bỏ skill.
- File đã tạo/sửa: `evals/` (mới), `scripts/update_base.py` (`evals` vào `KIT_ONLY_FILES`, bỏ được cả thư mục), `.gitattributes`, `.gitignore` (`evals/results/`), `.agents/skills/updating-from-base/SKILL.md`.
- Session state mới: không có. Cấu hình cần có: không.
- Tool **không** nhận thư mục `evals/` (bị bỏ khi tách / cập nhật khung, không có trong bản nén tải về).
- Đã xác thực: `evals/run.py --selftest` — 4 lời giải mẫu đạt, 4 khung trống trượt.

## [2026-12-22] Tin được kết quả, bác sĩ tool, chia sẻ cho nhóm, AI trong tool an toàn

- **Tất cả là ĐỀ XUẤT**: khung có sẵn code nhưng không bật. Người dùng nhắc tới việc liên quan → AI hỏi 1 câu kèm lợi ích, đồng ý mới thêm (bảng trong `AGENTS.md` mục 4). `app.py` và `config/.env.example` giữ nguyên.

- **Tin được kết quả:** `scripts/expect.py` để viết `scripts/verify_<ten>.py` ngắn gọn; kết quả ghi vào `data/samples/ket_qua_kiem_tra.json` và tool hiện ở thanh bên "Đã kiểm tra kết quả: 5/5 đạt" khi bật `show_verification()` (`src/utils/trust.py`). `check.py` cảnh báo khi có code trong `src/services/` mà chưa có script xác thực.
- **Bác sĩ tool:** `scripts/doctor.py` (check.py, thư viện có bản mới, khung mới, model AI / API trong code, độ cũ của lần xác thực) + skill `maintaining-tool`; lịch sử khám ở `contexts/features/health_log.md`. `check.yml` có job `health` mỗi tháng thử nâng thư viện — tool bật bằng biến repo `HEALTH_CHECK=on`.
- **Chia sẻ cho nhóm:** `src/auth/` — `APP_AUTH=off|password|proxy`, mỗi người một tài khoản (mật khẩu băm PBKDF2), chặn 10 phút sau 5 lần sai, màn hình "Người dùng" cho quản trị viên (tạo / khoá / đặt lại mật khẩu / xoá, nhật ký + tải CSV), `require_role()`, `log_activity()`. Bật bằng cách thêm `require_login()` + `admin_pages()` vào `app.py` (`team_sharing.md`); `check.py` tự mở thử khi đã bật.
- **AI & dữ liệu:** `src/utils/ai_client.py` (`ask_ai()` cho mọi API kiểu OpenAI-compatible, kể cả Ollama trên máy), `ai_budget.py` (hạn mức `AI_DAILY_LIMIT_USD`, sổ chi phí), `privacy.py` (ẩn danh), `data_sources.py` (Google Sheets chia sẻ bằng link). Quy tắc mới: `contexts/rules/ai_in_tool.md`, `data_sources.md`, `team_sharing.md`.
- File đã sửa: `src/utils/ui.py` (`text(key, table)`), `scripts/check.py`, `.github/workflows/check.yml`, `AGENTS.md`, `contexts/rules/*.md`, skill `verifying-tool-results`.
- Session state mới: `auth_user` (dict tên + quyền, do `src/auth/` quản lý).
- Cấu hình mới (chỉ khi bật): `APP_AUTH`, `APP_ADMIN_USER`, `APP_ADMIN_PASSWORD`, `AI_BASE_URL`, `AI_API_KEY`, `AI_DAILY_LIMIT_USD`.
- Đã xác thực: AppTest toàn bộ luồng đăng nhập (sai mật khẩu, quản trị, tạo tài khoản, người dùng thường không thấy màn hình quản trị, khoá tài khoản, chặn sau 5 lần sai, đăng xuất, nhật ký); `ask_ai()` với máy chủ AI giả (hạn mức, lỗi 404, mất mạng, sổ chi phí); `read_google_sheet()` với sheet công khai thật; `expect.py` + thanh bên với một tool thử (có trường hợp cố ý sai); `doctor.py` với thư viện bị hạ bản.

## [2026-12-22] Đề xuất cho lĩnh vực cần kiểm chứng (sức khoẻ, dinh dưỡng, thuốc, pháp luật, tài chính...)

- Skill `researching-before-building` mục 3: trước khi dùng số liệu chuyên môn, AI **hỏi nguồn** (người dùng gửi tài liệu / AI tìm nguồn chính thống để họ duyệt / cả hai), rồi liệt kê các lớp kiểm chứng để người dùng chọn: hiện nguồn trên tool, dòng lưu ý, chuyên gia duyệt, phép thử từ ví dụ trong tài liệu, cảnh báo vượt ngưỡng, hẹn ngày xem lại nguồn. Số chưa có nguồn được duyệt không đưa vào tool như số thật.
- `data/sources.json` + `show_sources()` trong `src/utils/trust.py` (thanh bên "Nguồn tài liệu", ai duyệt, dòng lưu ý); `scripts/doctor.py` nhắc nguồn quá hạn `review_before`.
- `AGENTS.md` mục 4: thêm dòng vào bảng "Tính năng có sẵn — CHỈ ĐỀ XUẤT".
- Đã xác thực: AppTest thanh bên với 2 nguồn (1 đã duyệt, 1 chưa) + dòng lưu ý; doctor báo đúng nguồn quá hạn.

## [2026-12-22] Đề xuất: xuất file theo mẫu, gửi thông báo, tự chạy theo giờ

- `src/utils/documents.py` (điền mẫu Word bằng docxtpl — tool tự `uv add docxtpl` khi dùng; xuất hàng loạt .zip; sang PDF bằng LibreOffice nếu có), `src/utils/notify.py` (email SMTP, Telegram, webhook; tối đa 50 người nhận), `scripts/run_job.py` + `src/utils/jobs.py` (việc định kỳ `src/jobs/<ten>.py`, ghi kết quả `outputs/jobs/`, chống chạy chồng, báo lỗi qua `JOB_ALERT`, nút Chạy ngay).
- Quy tắc mới: `contexts/rules/documents.md`, `contexts/rules/automation.md` (Coolify Scheduled Tasks, Task Scheduler, cron). `AGENTS.md` mục 4: thêm 3 dòng đề xuất. `check.py`: việc trong `src/jobs/` phải có `run()`.
- Đã xác thực: mẫu Word tiếng Việt (giữ in đậm, bảng), hàng loạt + trùng tên file, thiếu ô, không có LibreOffice; email qua máy chủ SMTP giả (người nhận, tiêu đề có dấu, file đính kèm) + lỗi đăng nhập 535 (mock); Telegram / webhook qua máy chủ giả (tin, file, lỗi 401); run_job: thành công / lỗi dễ hiểu / lỗi kỹ thuật (ghi log) / báo lỗi Telegram / chống chạy chồng; job_panel + nút Chạy ngay bằng AppTest. Chưa thử với Gmail / Telegram / Coolify thật.

## [2026-12-22] Plugin Claude Code để AI tự tìm thấy khung (chỉ ở repo khung)

- `.claude-plugin/marketplace.json` + `plugins/streamlit-kit/` (plugin `streamlit-kit`, skill `build-tool`, biểu tượng): người không biết code nhờ AI "làm cho tôi cái tool..." → AI giới thiệu khung trong 1 câu, hỏi tên tool, **đồng ý mới cài** bằng `install.sh` / `install.ps1` (không cần gõ bàn phím: `STREAMLIT_KIT_NO_RUN=1`, tên qua tham số), rồi làm theo `AGENTS.md` của tool mới.
- Cài: `/plugin install streamlit-kit --marketplace dducnv/streamlit-kit`. Sửa skill → tăng `version` trong `plugins/streamlit-kit/.claude-plugin/plugin.json` (người đã cài chỉ nhận bản mới khi số phiên bản đổi).
- `.claude-plugin`, `plugins` vào `KIT_ONLY_FILES` + export-ignore (tool không nhận). README: "Cách 4".
- Đã xác thực: `claude plugin validate --strict` cho plugin và marketplace; cài thử vào thư mục cấu hình tạm (`CLAUDE_CONFIG_DIR`) — cài được, bản 1.0.0, đang bật. Chưa thử AI có tự gợi ý đúng lúc không.

## [2026-12-22] `.gitignore` / `.dockerignore` chặn cả liên kết `.venv`

- `.venv/` → `.venv` (và `venv`): trước đây chỉ chặn thư mục, nên một liên kết (symlink) tên `.venv` lọt vào Git và khi gộp nhánh, Git xoá mất thư mục `.venv` thật.
