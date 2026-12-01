# Milestone 1 — Thu thập dữ liệu

M1 xây dựng corpus arXiv gồm metadata paper, metadata theo version, mã nguồn TeX/Bib và references từ Semantic Scholar, làm đầu vào cho phân tích tài liệu. Báo cáo này sử dụng bốn snapshot đã freeze, tổng 20.000 ID được giao và 32.936 version được lập lịch. Không chạy lại crawler khi biên dịch báo cáo.

Metadata của 20.000 paper đã xuất được. Trong 32.936 version, có 30.594 source chứa TeX, 2.223 source hợp lệ không có TeX và 119 source không tìm thấy. Có 32.909 reference snapshot thành công, 27 không tìm thấy. Bảng động trong [kết quả](results.md) phân biệt các mẫu số và trạng thái này.

Đây là triển khai báo cáo M1 với giới hạn bằng chứng công khai, chưa phải chứng nhận đáp ứng toàn bộ rubric. [Hiệu năng](performance.md) trình bày phép đo lịch sử có thiếu coverage; [hạn chế](limitations.md) đối chiếu từng yêu cầu.

- [Phương pháp và kiến trúc](methodology.md): luồng xử lý, tính bền vững và recovery.
- [Kết quả](results.md): coverage, so sánh range, kích thước và references.
- [Hiệu năng](performance.md): thời gian, process RSS, disk và mức đầy đủ của bằng chứng.
- [Hạn chế và đối chiếu rubric](limitations.md).
- [Tái tạo báo cáo](reproducibility.md): checksum, dependency pin và build có execution.

Nguồn yêu cầu: [đề bài chính thức](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/crawling/). Các bảng thống kê và hình được tạo bởi Python khi compile từ đúng 12 file handoff; không dùng raw corpus hoặc dữ liệu M2/M3.
