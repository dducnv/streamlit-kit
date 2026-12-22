# Khai báo website với Google và Bing

Làm **sau khi** website đã lên mạng (https://dducnv.github.io/streamlit-kit/ mở được). Mất khoảng 15 phút, chỉ làm một lần.

Vì sao cần: ChatGPT, Copilot, Perplexity, Gemini và phần trả lời AI trên Google đều tìm trên web rồi tóm tắt. Trang chưa được Google / Bing ghi nhận thì AI không thấy.

## 1. Google Search Console

1. Vào https://search.google.com/search-console, đăng nhập Google.
2. **Add property** → chọn ô bên phải **URL prefix** → dán `https://dducnv.github.io/streamlit-kit/` → Continue.
3. Chọn cách xác minh **HTML tag**. Google đưa một dòng dạng
   `<meta name="google-site-verification" content="xxxxxxxx" />`
   → gửi dòng đó cho AI, nhờ: *"thêm thẻ xác minh Google này vào trang chủ website (nhánh gh-pages) rồi đẩy lên"*.
4. Đợi 1–2 phút sau khi đẩy lên → bấm **Verify**.
5. Menu trái **Sitemaps** → ô "Add a new sitemap" gõ `sitemap.xml` → **Submit**.
6. Menu trái **URL inspection** → dán từng địa chỉ dưới đây → **Request indexing**:
   - https://dducnv.github.io/streamlit-kit/
   - https://dducnv.github.io/streamlit-kit/huong-dan.html
   - https://dducnv.github.io/streamlit-kit/tool-cho-ke-toan.html
   - https://dducnv.github.io/streamlit-kit/tool-cho-nhan-su.html
   - https://dducnv.github.io/streamlit-kit/tool-cho-ban-hang-online.html
   - https://dducnv.github.io/streamlit-kit/en/
   - https://dducnv.github.io/streamlit-kit/en/guide.html
   - https://dducnv.github.io/streamlit-kit/en/tools-for-accounting.html
   - https://dducnv.github.io/streamlit-kit/en/tools-for-hr.html
   - https://dducnv.github.io/streamlit-kit/en/tools-for-online-sellers.html

## 2. Bing Webmaster Tools (ChatGPT, Copilot dùng nhiều kết quả của Bing)

1. Vào https://www.bing.com/webmasters, đăng nhập (dùng được tài khoản Google).
2. Chọn **Import from Google Search Console** → cho phép → chọn website. Bing tự lấy cả sitemap.
3. Nếu không import được: **Add site** → dán địa chỉ như trên → xác minh bằng thẻ meta (gửi cho AI thêm vào như bước Google) → **Sitemaps** → `https://dducnv.github.io/streamlit-kit/sitemap.xml`.

## 3. Theo dõi

- Sau 3–7 ngày, Search Console → **Pages** cho biết trang nào đã được ghi nhận.
- Sau vài tuần, **Performance** cho biết người ta gõ câu gì mà ra trang của bạn → gửi danh sách đó cho AI để viết thêm trang đúng nhu cầu.
- Thử hỏi Perplexity / ChatGPT (bật tìm kiếm): *"làm sao tự làm tool gộp file Excel mà không biết code"* để xem đã được nhắc chưa.
