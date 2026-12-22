<!-- Pull Request vào nhánh main (gửi nhầm vào stable sẽ được bot chuyển sang main). Open PRs against main. -->

## Thay đổi gì, vì sao? / What and why?



## Tự kiểm / Checklist

- [ ] Đã chạy `scripts/check.py` và đạt / `scripts/check.py` passes
- [ ] Sửa skill ở `.agents/skills/` (không sửa `.claude/skills/`) và đã chạy `scripts/bootstrap.py` — nếu có sửa skill
- [ ] Thêm thư viện bằng `uv add` (không sửa tay `uv.lock` / `requirements.txt`) — nếu có
- [ ] Thay đổi ảnh hưởng tool đang dùng → đã ghi một mục cuối `contexts/base_changelog.md`
- [ ] Chữ hiển thị cho người dùng: lời thường, không thuật ngữ / User-facing text is plain language
