# Đối chiếu yêu cầu M1/M2 và evidence còn thiếu

Đối chiếu ngày **04/12/2026**, từ [đề M1](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/crawling/#report-requirements-jupyter-book) và [đề M2](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/parsing/#report-requirements-jupyter-book). Đây là audit evidence của book, không chứng nhận đạt toàn bộ rubric hoặc chạy lại pipeline. Các trang frozen giữ nguyên; evidence mới nằm ở các trang bổ sung.

## M1 — coverage và resource lịch sử

| Nhóm yêu cầu | Evidence trong book | Phần chưa được chứng minh |
|---|---|---|
| Assigned papers, success và mọi version | [Kết quả M1](../m1/results.md), [phương pháp](../m1/methodology.md) | Exported metadata khác full-source success; chưa có independent audit mọi historical version key |
| Kích thước trước/sau bỏ figure | M1 C4, distributions và n riêng | Proxy unpacked/kept, chưa có matched figure-only reduction |
| References/paper và metadata success | M1 C5, query snapshot/union | Query success không chứng minh đầy đủ/chính xác từng reference; missing khác zero |
| Runtime/paper, average và discovery | [Hiệu năng M1](../m1/performance.md), C6 | Observed spans gồm wait/overlap; tám session incomplete, exact mean active/assigned vẫn null |
| Max/mean RAM | M1 C7, time-weighted process RSS | Sampling có thể bỏ spike; không phải concurrent full-system RAM |
| Peak disk, final storage | M1 C8, [supplemental](../m2/supplemental-evidence.md) | Touched-path peak và export bytes có scope riêng; canonical scan partial, full-corpus final/peak chưa đo |
| Colab CPU E2E của toàn hệ thống | Historical provenance/receipts | Chưa có M1 live-network benchmark đầy đủ, đồng nhất hardware và lịch sử E2E; microbenchmark parser không lấp gap này |

Các giới hạn này giữ nguyên [M1 limitations](../m1/limitations.md). API wait/effective crawler time chưa đủ combined evidence; không tự lấy wall trừ wait hoặc điền zero.

## M2 — processed data và microbenchmark độc lập

| Nhóm yêu cầu | Evidence trong book | Phần chưa được chứng minh |
|---|---|---|
| Multi-file/hierarchy và standardized BibTeX/dedup logic | [Methodology](../m2/m2-methodology.md), [standardization](../m2/m2-standardization.md), synthetic regressions | Structural counts/test không chứng nhận đúng semantic ở mọi custom macro hoặc compilation path |
| Parsing success, before/after elements/entries | [Kết quả M2](../m2/m2-results.md), M2-C1–C8 | Parsed là finalized tree theo policy, không semantic accuracy; empty không phải failed |
| Version coverage từng publication | Frozen paired aggregates và [lookup/download tối giản 20.000 ID](../m2/m2-version-coverage.md), đã nghiệm thu private và cho phép phát hành riêng | Count coverage không chứng minh exact historical version membership; phần này vẫn unavailable |
| Parser wall và average publication time | [Historical M2](../m2/m2-performance.md); [CPU microbenchmark](../m2/cpu-microbenchmark.md) | Historical resume/invocation scope không phải full E2E; chưa đo parser-only E2E độc lập tách staging/finalization; run 4 bài không đại diện multi-version/toàn cohort |
| Max RAM, output size trên CPU-only Colab | Microbenchmark: sampled tree RSS, parent peak riêng, local sample output; historical core stats riêng | Sampling/parent/full-system scope khác nhau; output sample không thay final corpus tree/peak |
| Accuracy và cross-version behavior | M2 structural gates, tests, warning counts và [limitations](../m2/m2-limitations.md) | Chưa có semantic QC receipt toàn corpus; microbenchmark 4 bài không kiểm thử cross-version dedup; 1.330 warnings không được coi là zero warnings |

## Build, reproducibility và submission

Book chung có M1/M2/supplemental, tables/figures sinh lúc compile. Validators kiểm SHA/schema/lineage/scopes; CI thực thi tests, strict build, negative builds và browser desktop/mobile. [Tái lập M1](../m1/reproducibility.md), [M2](../m2/m2-reproducibility.md), [intake](supplemental-inputs.md) ghi producer/runtime pins; môi trường CPU nhỏ được ghi trong aggregate.

Code ở một repo cumulative, book ở repo riêng/Pages; không đưa private corpus vào source repo. Cần operator kiểm tra ngôn ngữ chính thức của chương trình, quyền truy cập public links và nộp Moodle đúng hạn. Không coi một PR preview là bản đã deploy; kết quả kiểm Pages hiện tại được ghi riêng trong báo cáo review local. PR mới chỉ xuất bản sau review/merge của người dùng.

Không bổ sung metrics bằng suy rộng bốn bài, tái chạy pipeline hoặc chỉnh frozen baselines. Mọi gap còn lại được giữ rõ ràng thay vì gọi “complete”.
