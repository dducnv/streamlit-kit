# ĐƯA TOOL LÊN MÁY CHỦ BẰNG COOLIFY (TUỲ CHỌN — DÀNH CHO AI)

> Chỉ dùng khi người dùng **muốn đưa tool lên mạng cho nhiều người cùng dùng**. Người dùng thường không biết Coolify / Docker:
> AI đọc file này rồi hướng dẫn **từng bước bằng lời thường** (bấm vào đâu, điền gì), không bảo họ tự đọc file.
> Người dùng không có máy chủ Coolify → hỏi họ / người quản lý đang dùng dịch vụ gì, đừng tự giả định.

Tool đã có sẵn `Dockerfile` — **không cần viết thêm cấu hình nào**. Chỉ cần điền đúng vài ô trên Coolify.

## Bước 1. Đưa code tool lên Git

Tạo một repo **trống, private** cho tool (vd `tool-bao-cao`), rồi trong thư mục tool chạy:
```bash
git add .
git commit -m "Tool bao cao"
git branch -M main
git remote add origin <link-repo-cua-tool>
git push -u origin main
```
> Không quen lệnh? Nhờ AI: *"Đẩy tool này lên repo <link> giúp tôi."*
> `config/.env` (chứa key thật) đã được chặn, không bị đẩy lên Git.

## Bước 2. Tạo ứng dụng trên Coolify

**+ New → Application** → chọn nguồn Git đã kết nối → chọn repo của tool, branch `main`, rồi điền:

| Ô trên Coolify | Giá trị |
|---|---|
| Build pack | **Dockerfile** |
| Base Directory | `/` |
| Dockerfile Location | `/Dockerfile` |
| Ports Exposes | `8501` |

Không cần bật **Healthcheck** trên Coolify — `Dockerfile` đã có sẵn.

## Bước 3. Điền API key

Vào **Environment Variables → Developer view**, dán các key mà tool cần (lấy từ `config/.env` trên máy bạn), mỗi key kèm dòng `# coolify: buildtime=false` phía trên:
```
# coolify: buildtime=false
APP_TITLE=Tool Báo Cáo
# coolify: buildtime=false
OPENAI_API_KEY=sk-...
```
`buildtime=false` = key chỉ dùng lúc chạy → sau này đổi key chỉ cần bấm **Restart**, không phải build lại.

## Bước 4. (Nếu tool lưu file: video, ảnh, CSV...) Giữ file khi deploy lại

**Persistent Storage → Add → Volume Mount**, **Destination Path**: `/app/outputs`

Không làm bước này thì file trong `outputs/` sẽ mất mỗi lần deploy lại.

## Bước 5. (Bắt buộc) Đặt đăng nhập cho tool

Không đặt thì ai biết link cũng dùng được tool (và tiêu tiền API của bạn). Chọn một trong hai:

- **Mỗi người một tài khoản (khuyên dùng):** thêm vào Environment Variables `APP_AUTH=password` và `APP_ADMIN_PASSWORD=<mật khẩu mạnh>` (cùng dòng `# coolify: buildtime=false`), **bắt buộc** làm Bước 4. Đăng nhập bằng `admin` → màn hình **Người dùng** để tạo tài khoản, xem nhật ký. Chi tiết: `team_sharing.md`.
- **Một mật khẩu chung:** **General → Security → Authentication** → **HTTP Basic Authentication** → điền Username, Password → Save, rồi thêm `APP_AUTH=proxy`.

## Bước 6. Deploy

Bấm **Deploy**, chờ build xong rồi mở link Coolify cấp.
Từ lần sau: sửa tool → `git push` lên `main` → Coolify tự deploy lại (nếu nguồn Git đã bật Auto deploy).

---

## Gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| Build lỗi `No module named ...` / `Could not find a version` | Thư viện chưa có trong `pyproject.toml` hoặc `requirements.txt` chưa được tạo lại → nhờ AI sửa (chạy `uv add` + `scripts/check.py`), push lại |
| Mở link báo `No available server` / 404 | App chưa chạy lên được → xem tab **Logs**, copy lỗi gửi cho AI |
| Trang trắng, chỉ hiện "Please wait..." | Kết nối WebSocket bị chặn → báo người quản trị Coolify kiểm tra proxy |
| Tool báo thiếu key | Kiểm tra lại **Environment Variables** (đúng tên key), rồi **Restart** |
| Lỗi khi lưu file / mất file sau deploy | Làm lại Bước 4 |

**Quản trị viên (1 lần):** kết nối Coolify với nơi chứa repo (GitHub App / GitLab / Gitea trong **Sources**) để các bạn chọn được repo private và tự deploy khi push.
