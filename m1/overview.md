# Milestone 1 — Thu thập dữ liệu

## 1. Mục tiêu

Milestone 1 tập trung xây dựng hệ thống thu thập dữ liệu các công trình nghiên cứu khoa học từ arXiv, đồng thời bổ sung thông tin tài liệu tham khảo từ Semantic Scholar.

Dữ liệu thu thập được là đầu vào phục vụ quá trình phân tích và chuẩn hóa tài liệu ở Milestone 2.

## 2. Phương pháp thực hiện

Hệ thống thu thập dữ liệu được xây dựng với các thành phần chính:

- **Thu thập metadata:** Lấy thông tin về các bài báo khoa học, bao gồm tiêu đề, tác giả, thời gian công bố và thông tin phiên bản.
- **Thu thập mã nguồn:** Tải mã nguồn tài liệu từ arXiv, phục vụ việc phân tích cấu trúc LaTeX ở milestone tiếp theo.
- **Thu thập tài liệu tham khảo:** Sử dụng Semantic Scholar API để bổ sung thông tin về các công trình được trích dẫn.
- **Quản lý phiên bản:** Theo dõi và lưu trữ dữ liệu tương ứng với các phiên bản của từng công trình.
- **Checkpoint và Resume:** Ghi nhận tiến độ và hỗ trợ tiếp tục thu thập dữ liệu sau khi quá trình chạy bị gián đoạn.
- **Kiểm tra tính toàn vẹn:** Sử dụng checksum và thông tin trạng thái để kiểm tra kết quả thu thập.
- **Xuất dữ liệu:** Tổ chức dữ liệu đầu ra thành các bảng có cấu trúc, phục vụ thống kê và xử lý tiếp theo.

Chi tiết về kiến trúc hệ thống, quy trình triển khai và các quyết định kỹ thuật sẽ được bổ sung trong báo cáo hoàn chỉnh.

## 3. Kết quả thu thập dữ liệu

Phần này sẽ trình bày các kết quả thực tế, bao gồm:

- Số lượng công trình và phiên bản được thu thập.
- Tỷ lệ thu thập thành công và các trạng thái lỗi.
- Thống kê kích thước dữ liệu nguồn.
- Số lượng tài liệu tham khảo.
- Thời gian thực thi và mức sử dụng tài nguyên hệ thống.

Các kết quả sẽ được thể hiện bằng bảng và biểu đồ được sinh từ dữ liệu thống kê.

**Trạng thái:** Đang chuẩn bị và tổng hợp dữ liệu từ các thành viên.

## 4. Hạn chế và hướng cải thiện

Báo cáo sẽ phân tích những vấn đề phát sinh trong quá trình thu thập dữ liệu, bao gồm giới hạn API, lỗi kết nối, nguồn tài liệu không có LaTeX, dữ liệu thiếu và giới hạn trong quá trình đo hiệu năng.

Các hạn chế sẽ được đánh giá dựa trên kết quả thực nghiệm, không suy đoán những số liệu chưa được ghi nhận.

## 5. Khả năng tái tạo kết quả

Phần này sẽ cung cấp các hướng dẫn cần thiết để cài đặt môi trường, cấu hình hệ thống, chạy chương trình và tạo lại các thống kê báo cáo từ dữ liệu đã thu thập.