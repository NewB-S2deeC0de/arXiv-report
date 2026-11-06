# Milestone 2 — Phân tích và chuẩn hóa dữ liệu

## 1. Mục tiêu

Milestone 2 tập trung xử lý mã nguồn LaTeX đã thu thập ở Milestone 1 nhằm trích xuất nội dung khoa học thành dữ liệu có cấu trúc.

Hệ thống cần nhận diện các thành phần tài liệu, bảo toàn quan hệ phân cấp và chuẩn hóa nội dung để phục vụ những tác vụ phân tích tiếp theo.

## 2. Các nội dung chính

### 2.1. Tập hợp mã nguồn LaTeX

Xác định tệp LaTeX gốc và xử lý các tệp được tham chiếu thông qua `\input` và `\include`, nhằm xây dựng nội dung tài liệu theo đúng thứ tự.

### 2.2. Xây dựng cấu trúc phân cấp

Phân tích cấu trúc tài liệu, bao gồm các thành phần như chương, mục, tiểu mục, đoạn văn và danh sách.

### 2.3. Phân tích các thành phần nội dung

Trích xuất các thành phần chi tiết như câu, biểu thức toán học, hình ảnh và bảng, đồng thời bảo toàn quan hệ với các thành phần cha.

### 2.4. Chuẩn hóa nội dung

Xử lý các lệnh định dạng LaTeX, chuẩn hóa văn bản và biểu thức toán học, đồng thời duy trì những thông tin có ý nghĩa khoa học.

### 2.5. Trích xuất và chuẩn hóa tài liệu tham khảo

Nhận diện các mục tài liệu tham khảo, chuyển đổi thành dữ liệu có cấu trúc và xử lý các khóa trích dẫn liên quan.

### 2.6. Loại bỏ dữ liệu trùng lặp

Phát hiện và hợp nhất những thành phần nội dung hoặc tài liệu tham khảo trùng lặp giữa các phiên bản của cùng một công trình, đồng thời duy trì cấu trúc tài liệu theo từng phiên bản.

### 2.7. Kiểm thử và đánh giá

Đánh giá tính chính xác của quá trình phân tích, khả năng xử lý các trường hợp đặc biệt và hiệu năng của hệ thống.

## 3. Kết quả thực nghiệm

Phần này sẽ trình bày các thống kê về tỷ lệ phân tích thành công, số lượng thành phần được trích xuất, hiệu quả loại bỏ trùng lặp, thời gian xử lý và tài nguyên sử dụng.

Các kết quả sẽ được bổ sung sau khi quá trình tích hợp và kiểm thử hoàn tất.

## 4. Trạng thái thực hiện

**Nội dung Milestone 2 đang được phát triển và hoàn thiện.**

Báo cáo chi tiết về phương pháp triển khai, dữ liệu đầu ra, kết quả thực nghiệm và các hạn chế sẽ được cập nhật tại đây.