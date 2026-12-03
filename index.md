# Dự án Khoa học Dữ liệu arXiv

Chào mừng đến với báo cáo dự án thu thập và xử lý dữ liệu khoa học từ **arXiv**.

Jupyter Book này trình bày quá trình xây dựng hệ thống thu thập dữ liệu, phân tích tài liệu khoa học và tổ chức dữ liệu có cấu trúc phục vụ các tác vụ xử lý tiếp theo.

## Tổng quan dự án

Dự án được chia thành hai cột mốc chính:

- **Milestone 1 — Thu thập dữ liệu (Data Crawling):** Thu thập metadata, các phiên bản tài liệu, mã nguồn LaTeX và thông tin tài liệu tham khảo từ arXiv và Semantic Scholar.
- **Milestone 2 — Phân tích và chuẩn hóa (Parsing and Standardization):** Phân tích mã nguồn LaTeX, xây dựng cấu trúc phân cấp tài liệu, trích xuất các thành phần nội dung và chuẩn hóa dữ liệu.

## Mã nguồn dự án

Mã nguồn của hệ thống được quản lý tại:

[GitHub — NewB-S2deeC0de/arXiv](https://github.com/NewB-S2deeC0de/arXiv)

## Cấu trúc báo cáo

Báo cáo gồm các chương tương ứng với từng milestone. Mỗi chương sẽ trình bày mục tiêu, phương pháp triển khai, kết quả thực nghiệm và những hạn chế của hệ thống.

Các bảng thống kê và biểu đồ sẽ được tạo từ dữ liệu thực tế để bảo đảm khả năng kiểm chứng và tái tạo kết quả.

## Trạng thái báo cáo

[M1](m1/overview.md) đã có báo cáo từ snapshot thống kê được khóa checksum, bảng/biểu đồ thực thi khi build và giới hạn bằng chứng công khai. [M2](m2/overview.md) đã có báo cáo parsing/standardization từ handoff khóa checksum, với bảng/biểu đồ thực thi và giới hạn QC/benchmark/lineage được công khai.
