# Nhánh gh-pages — website giới thiệu Streamlit Kit

Website: https://dducnv.github.io/streamlit-kit/ (GitHub Pages, nguồn: nhánh này, thư mục gốc).

- Sửa nội dung trong `_pages/<ngôn ngữ>/*.html` (khối `<!--meta ... -->` đầu file là mã trang `key`, tiêu đề, mô tả, dữ liệu cho Google).
- Trang cùng `key` ở các ngôn ngữ là bản dịch của nhau: nút chuyển ngôn ngữ, thẻ hreflang và sitemap tự sinh.
- Thêm ngôn ngữ: thêm mục vào `LANGS` trong `_build.py` + thư mục `_pages/<mã>/` với các trang cùng `key`.
- Phần đầu / chân trang, menu theo từng ngôn ngữ nằm trong `_build.py`.
- Dựng lại: `python3 _build.py` → tạo các file `.html` ở thư mục gốc và `sitemap.xml`. Commit cả file dựng ra.
- `_marketing/`: bài đăng mẫu, kịch bản video, hướng dẫn khai báo Google / Bing (không đưa lên web).

Nhánh này độc lập với `main` / `stable`: tool tạo từ khung không nhận các file ở đây.
