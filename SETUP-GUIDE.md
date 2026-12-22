# HƯỚNG DẪN NHANH — TẠO TOOL MỚI

## Bước 1. Tải khung về (chỉ làm 1 lần cho mỗi tool)

**Dễ nhất:** mở công cụ AI ở thư mục `C:\Projects` (macOS: thư mục bất kỳ), dán:
> *"Tạo tool mới từ https://github.com/dducnv/streamlit-kit. Hỏi tôi tên tool trước, tải về thư mục mang tên đó rồi làm theo AGENTS.md bên trong."*

**Tên thư mục:** chữ thường, không dấu, không khoảng trắng, nối bằng `-` — vd "Tool Báo Cáo" → `tool-bao-cao`. Tên có dấu hiển thị trên tool do AI đặt riêng.

**Hoặc dán một dòng lệnh** (không cần Git, lệnh tự hỏi tên tool):
- **Windows** — mở **PowerShell**: `irm https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.ps1 | iex`
- **macOS** — mở **Terminal**: `curl -fsSL https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.sh | bash`

**Hoặc tự gõ lệnh Git** (thay `ten-du-an` bằng tên thư mục):

**Windows** — mở **PowerShell**, dán từng dòng:
```powershell
mkdir C:\Projects -Force; cd C:\Projects
git clone https://github.com/dducnv/streamlit-kit.git ten-du-an
```

**macOS** — mở **Terminal**:
```bash
git clone https://github.com/dducnv/streamlit-kit.git ten-du-an
```

> Báo lỗi `git is not recognized`? Cài Git: `winget install -e --id Git.Git`, đóng PowerShell, mở lại rồi làm lại Bước 1.
> Hoặc trên GitHub bấm **Code → Download ZIP**, giải nén vào `C:\Projects\` và đổi tên thư mục.
>
> AI tự tách tool khỏi repo khung và tự cập nhật khi khung có bản mới — bạn không cần làm gì thêm.

## Bước 2. Chạy tool

- **Windows:** vào `C:\Projects\ten-du-an`, nháy đúp **`run.bat`**
- **macOS:** trong Terminal gõ `./run.sh`

Lần đầu mất vài phút (tự cài Python và thư viện). Xong sẽ tự mở trình duyệt.

## Bước 3. Xây tool bằng AI

Mở thư mục `ten-du-an` bằng Claude Code / Cursor / Codex, rồi mô tả tool, ví dụ:
> *"Tôi muốn làm tool: tôi tải lên file Excel, tool tính tổng theo từng nhóm, vẽ biểu đồ và cho tôi tải file kết quả về."*

## Bước 4. Điền khoá truy cập (nếu tool cần)

Tool dùng dịch vụ bên ngoài (AI, gửi tin nhắn...) sẽ hiện ô **"Cần khoá truy cập"**. AI sẽ chỉ bạn lấy khoá ở đâu; dán khoá vào ô đó rồi bấm **Lưu**. Chỉ cần làm một lần.

## (Tuỳ chọn) Đưa tool lên mạng cho nhiều người dùng

Nhờ AI: *"Hướng dẫn tôi đưa tool này lên mạng cho cả nhóm dùng."*

---

**Gặp lỗi?** Copy thông báo lỗi gửi cho AI kèm câu:
> *"Đọc contexts/rules/environment_setup.md và sửa lỗi này giúp tôi."*

**Lưu ý:** đừng để thư mục trong OneDrive / Desktop. Đừng gửi file `config\.env` (chứa khoá của bạn) cho ai.
