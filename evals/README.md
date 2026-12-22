# Bộ bài thử đo quy tắc (evals)

Chỉ dùng ở repo khung: tool của người dùng không nhận thư mục này.

Mục đích: biết **chắc** AGENTS.md và các skill có giúp AI làm tool đúng hơn không, và biết sửa quy tắc thì tốt lên hay tệ đi.
Bộ thử cho AI làm từng bài như một người không biết code, rồi chấm tự động.

## Cách chấm

Mỗi bài trong `tasks/<bài>/task.py` có:
- `PROMPT`: lời nhờ của người dùng. `ANSWERS`: câu trả lời soạn sẵn nếu AI hỏi lại.
- `build()`: tạo **dữ liệu mẫu** (đặt trong `data/mau/` cho AI dùng) và **dữ liệu ẩn** (AI không thấy, dùng để chấm). Dữ liệu ẩn có con số khác hẳn, nên tool phải tính thật chứ không gõ sẵn kết quả.
- `reference/`: lời giải mẫu, dùng để kiểm tra chính bộ chấm.

| Bài | Đo cái gì |
|---|---|
| `gop_excel` | Gộp nhiều file Excel, tổng doanh thu từng cửa hàng |
| `doi_chieu` | Hai file khác tên cột, tìm hoá đơn thiếu / lệch tiền |
| `cham_cong` | Quy định chuyên môn (đi muộn, về sớm, ngày công) |
| `ai_phan_loai` | Gọi API: khoá đặt đúng chỗ, hiện ô nhập khoá khi thiếu, chỉ gọi khi bấm nút, báo lỗi dễ hiểu khi mất mạng |

Chấm trên tool AI làm xong (`harness/`):
- **Chạy được và ra đúng** (`grade_app.py`): mở tool bằng Streamlit AppTest (máy mới, chưa có khoá, chặn mạng), tải dữ liệu ẩn lên, bấm nút, tìm từng con số đúng trên màn hình. Đặt thêm một file sai mẫu, tool phải báo lỗi dễ hiểu và không văng lỗi.
- **Tuân thủ khung** (`grade_static.py`): `check.py` đạt, đã ghi `project_overview.md` / `feature_log.md`, đã lưu phiên bản, có file service, không có khoá trong code...

## Phiên bản quy tắc (`variants.json`)

- `kit`: khung nguyên bản.
- `bare`: bỏ AGENTS.md, contexts, skill; chỉ còn một câu "làm tool Streamlit". Đây là mốc để so sánh.
- `no-skills`: giữ AGENTS.md, bỏ skill.

Muốn thử một bản quy tắc mới thì thêm một mục vào `variants.json` (`remove` / `write` file).

## Chạy

```bash
# 1. Kiểm tra bộ chấm (miễn phí, không gọi AI): lời giải mẫu phải đạt, khung trống phải trượt
.venv/bin/python evals/run.py --selftest

# 2. Cho AI làm thật (TỐN PHÍ: mỗi lần khoảng vài USD và 10–30 phút)
.venv/bin/python evals/run.py --tasks gop_excel --variants kit,bare --repeat 2
.venv/bin/python evals/run.py --model sonnet --budget 3
.venv/bin/python evals/run.py --agent-cmd "codex exec --full-auto {prompt}"   # công cụ AI khác
```

Kết quả nằm ở `evals/results/<thời gian>/report.md` (không lên Git). Thư mục làm việc của từng lần thử nằm trong thư mục tạm của máy, để xem lại tool AI đã làm.

Cần có: `claude` (Claude Code) đã đăng nhập, `uv` (tool cài thư viện bằng `uv sync` như người dùng thật), `git`.

## Lưu ý

- AI không ổn định: một lần đạt / trượt chưa nói lên gì. So sánh bằng `--repeat` từ 3 trở lên.
- AI chạy với `--dangerously-skip-permissions` (không hỏi quyền) trong thư mục tạm. **Nên chạy trong máy ảo / container.**
- Cài đặt, plugin, hook và MCP cá nhân bị bỏ qua (`--setting-sources project,local`, `--strict-mcp-config`). Riêng `~/.claude/CLAUDE.md` của máy vẫn được đọc, nên máy chấm nên để trống file này.
- Bài thử mới: chép một thư mục trong `tasks/`, viết `task.py` + `reference/`, rồi chạy `--selftest`.
