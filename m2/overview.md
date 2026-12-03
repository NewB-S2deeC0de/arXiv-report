# Milestone 2 — Phân tích và chuẩn hóa

M2 chuyển nguồn TeX nhiều file thành cây phân cấp theo version, chuẩn hóa nội dung và hợp nhất bibliography. Báo cáo sử dụng đúng 12 file thống kê đã freeze: 20.000 assigned/processed paper, 32.936 observed versions, ba bảng `elements`, `hierarchy`, `bibtex` đã kiểm chứng core. Không chạy parser khi build book.

Có 30.043 version xuất được finalized tree dưới `include_partial=true`, tương đương 91,22% observed versions; con số này không chứng minh mọi tree đã sạch hoặc đúng ngữ nghĩa. Có 18.078 paper có elements. [Kết quả](m2-results.md) tách empty, partial chưa finalized, failed, missing và pending theo đúng mẫu số.

Snapshot M2 khớp exact hashes của ba bảng và manifest trong release member inputs E1/E3 `e1-d7bb40a`. Đây là bằng chứng lineage đầu vào; chưa có receipts để xác minh từng run training/evaluation E2/E3, và E1 matching cases không phải M2 parsing QC.

- [Phương pháp hierarchy và multi-file](m2-methodology.md).
- [Standardization và dedup](m2-standardization.md).
- [Kết quả và chất lượng dữ liệu](m2-results.md).
- [Thời gian, RAM, storage và evidence](m2-performance.md).
- [Rubric mapping và giới hạn](m2-limitations.md).
- [Freeze, provenance và tái tạo book](m2-reproducibility.md).

[Rubric M2](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/parsing/) được đối chiếu ngày 03/12/2026. Chương này công bố các kết quả có bằng chứng và những phần chưa đo, chưa tuyên bố full rubric compliance.
