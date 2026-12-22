# Bài đăng mẫu

Sửa lại cho đúng giọng của bạn trước khi đăng. Nguyên tắc chung:

- **Đọc nội quy nhóm trước.** Nhiều nhóm cấm quảng cáo; khi đó đăng dạng chia sẻ kinh nghiệm, để link ở bình luận đầu tiên.
- **Kèm ảnh hoặc video thật** (ảnh tool chạy, đoạn quay màn hình). Bài có hình được xem nhiều hơn hẳn.
- **Nói rõ bạn là người làm ra khung** — minh bạch thì được tin hơn.
- **Không đăng cùng một bài vào nhiều nhóm trong một ngày** (dễ bị đánh dấu spam). Mỗi nhóm một bài viết riêng cho nghề đó.
- **Trả lời bình luận** trong 1–2 giờ đầu: bài được đẩy lên cao hơn, và câu hỏi của người đọc là ý tưởng cho trang / video tiếp theo.

Link dùng chung:
- Website: https://dducnv.github.io/streamlit-kit/
- Hướng dẫn: https://dducnv.github.io/streamlit-kit/huong-dan.html

---

## 1. Bài chung — nhóm về AI, ChatGPT, làm việc hiệu quả

> Mình làm một khung miễn phí để **người không biết code tự làm tool cho công việc** bằng cách nói chuyện với AI, muốn chia sẻ với mọi người.
>
> Bối cảnh: nhiều người dùng ChatGPT để viết code Excel / Python nhưng tắc ở bước cài đặt, chạy, sửa lỗi. Khung này cho các công cụ AI viết code (Claude Code, Cursor, Codex) một bộ quy tắc để tự làm hết phần kỹ thuật:
>
> - Bạn chỉ mô tả: *"tôi tải lên các file Excel bán hàng, tool gộp lại, tính doanh thu theo tháng, vẽ biểu đồ, cho tải file về"*.
> - AI viết code, tự cài Python và thư viện, tự mở thử từng màn hình, chạy lại phép tính với dữ liệu mẫu rồi mới báo xong.
> - Nháy đúp một file là tool mở trên trình duyệt, chạy ngay trên máy bạn.
> - Sửa hỏng thì nói "quay lại bản trước".
>
> Mã nguồn mở, miễn phí. Bạn chỉ cần một công cụ AI viết code. Hướng dẫn từng bước cho người mới: [link ở bình luận]
>
> Mọi người làm nghề gì, đang tốn thời gian vào việc lặp lại nào? Bình luận để mình gợi ý thử tool phù hợp.

---

## 2. Nhóm kế toán

> **Cuối tháng gộp sổ 8 chi nhánh bằng tay — mình thử nhờ AI làm tool, không viết dòng code nào.**
>
> Mình mô tả cho AI đúng một đoạn:
> *"Tôi có file Excel sổ chi tiết của 8 chi nhánh, cùng mẫu cột Ngày, Số chứng từ, Tài khoản, Diễn giải, Nợ, Có. Làm tool cho tôi tải lên nhiều file, gộp lại, thêm cột Chi nhánh theo tên file, tổng hợp Nợ/Có theo tài khoản và chi nhánh, cho tải file Excel kết quả."*
>
> Khoảng [X] phút sau có tool chạy trên máy: kéo thả 8 file → ra bảng tổng hợp → tải về. [ảnh]
>
> Một số tool khác anh chị em kế toán có thể làm tương tự: đối chiếu công nợ với bảng khách gửi, tìm hoá đơn trùng số + mã số thuế, báo cáo chi phí theo bộ phận có biểu đồ. Câu mẫu cho từng tool mình để ở đây: [link tool-cho-ke-toan ở bình luận]
>
> Lưu ý: tool chạy trên máy mình, file không gửi đi đâu. Khi nhờ AI làm thì đưa file mẫu đã thay số liệu thật. Công thức thuế thì nên đưa văn bản cho AI chứ đừng để nó tự đoán.

---

## 3. Nhóm nhân sự / C&B

> **Tổng hợp chấm công từ file máy chấm công — tự làm tool bằng AI, không cần IT.**
>
> File máy chấm công xuất ra mỗi dòng một lần quẹt thẻ, cuối tháng phải đếm công, đi muộn, tăng ca từng người. Mình nhờ AI làm tool với yêu cầu:
> *"Ca 8:00–17:00, nghỉ trưa 12:00–13:00. Tính cho từng người: số ngày công, số lần đi muộn quá 10 phút, số giờ làm thêm sau 17:30, cho tải bảng tổng hợp."*
>
> Kết quả: [ảnh]. Tool chạy trên máy, dữ liệu nhân viên không phải gửi đi đâu.
>
> Làm tương tự được: tính phép năm còn lại theo thâm niên, lọc hồ sơ thiếu CCCD / số tài khoản, báo cáo tỷ lệ nghỉ việc theo phòng ban. Câu mẫu: [link tool-cho-nhan-su ở bình luận]

---

## 4. Nhóm bán hàng online

> **Bán 3 sàn, mỗi sàn một file đơn — mình làm tool gộp đơn + tính lãi thật từng sản phẩm bằng AI.**
>
> Mỗi sàn xuất file Excel với tên cột khác nhau, tính lãi sau phí sàn, phí ship, mã giảm giá rất mất thời gian. Mình đưa AI 1 file mẫu của mỗi sàn + file giá vốn, nói:
> *"Đưa về một bảng chung, tính lãi từng sản phẩm trong tháng sau phí sàn, phí vận chuyển và giảm giá, sắp xếp sản phẩm lãi nhiều nhất và đang lỗ."*
>
> [ảnh tool]. Không cần đăng ký API gì, chỉ cần tải file từ trang quản lý của sàn.
>
> Làm thêm được: cảnh báo mã sắp hết hàng, viết mô tả sản phẩm hàng loạt bằng AI. Câu mẫu: [link tool-cho-ban-hang-online ở bình luận]

---

## 5. Bài dài cho Viblo / Spiderum / blog

Tiêu đề gợi ý: **"Người không biết code có tự làm được phần mềm cho công việc bằng AI không? Mình thử và đây là cách"**

Dàn ý:
1. Vấn đề: chat với AI ra code nhưng không chạy được; thuê lập trình thì đắt với việc nhỏ.
2. Khác biệt giữa AI chat và AI viết code làm việc trên máy (Claude Code, Cursor, Codex).
3. Vì sao AI vẫn hay làm hỏng: không biết đặt file ở đâu, bịa API, quên kiểm tra → cần bộ quy tắc.
4. Demo: một tool thật từ câu mô tả đến lúc chạy (ảnh từng bước).
5. Giới hạn trung thực: không thay phần mềm lớn, vẫn cần kiểm tra kết quả, công cụ AI có phí.
6. Link khung + hướng dẫn.

---

## 6. Diễn đàn Streamlit (tiếng Anh) — discuss.streamlit.io, mục "Show the Community!"

> **Streamlit Kit: a starter kit that lets non-coders build Streamlit tools by talking to an AI agent**
>
> I built an open-source template for people who can't code but want small internal tools (merge Excel files, reports, data checks). It ships rules for AI coding agents (AGENTS.md + skills), so Claude Code / Cursor / Codex can scaffold, install (uv, no Python needed upfront), self-check every page and save versions the user can roll back to.
>
> Repo: https://github.com/dducnv/streamlit-kit — feedback welcome, especially from people who teach Streamlit to non-developers.
