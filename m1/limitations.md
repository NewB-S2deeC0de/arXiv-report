# Hạn chế và đối chiếu rubric

Đối chiếu [Report Requirements](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/crawling/) ngày 01/12/2026. “Đủ bằng chứng” dưới đây luôn giới hạn trong cohort/scope đã mô tả. Snapshot được người vận hành xác nhận là cuối; completion marker upstream không có binding nội dung export và không tự chứng minh tất cả job thành công.

| Yêu cầu | Mức bằng chứng | Nguồn và giới hạn |
|---|---|---|
| Paper collected/success | Đủ cho assigned IDs và exported metadata | `coverage.assigned_papers/exported_papers/paper_export_rate`, C1–C3; không suy ra full source success |
| Full-version crawl | Partial | `coverage.*_versions_total`, status; không kiểm chứng độc lập mọi historic revision |
| Before/after figure removal | Proxy | `source.mean_*`, distributions, C4; unpacked/kept có n riêng, chưa có matched figure-only reduction |
| References per paper | Đủ cho union có snapshot | `references.mean_paper_union_with_snapshot`, sample count, C5; union có thể gồm legacy; missing khác zero |
| Reference metadata success | Chưa đo từng reference | `coverage.reference_version_success_rate` chỉ proxy query snapshot; chưa audit accuracy/completeness metadata |
| Runtime per paper/average | Partial | `performance.paper_observed_span_*`, C6; gồm chờ/overlap; active mean null do session incomplete |
| Discovery time | Partial | `discovery_observed_span_seconds`, C6; event spans không phải exclusive CPU |
| RAM maximum/average | Đủ cho process RSS lấy mẫu | `rss_peak_bytes`, `rss_time_weighted_mean_bytes`, `rss_sampled_seconds`, C7; có thể bỏ lỡ spike |
| Maximum disk | Partial | `disk_observed_peak_bytes`, scope `session_touched_paths`, C8; chưa đo peak full-system/full-dataset |
| Final output storage | Chưa đo full tree | `final_data_logical_bytes=null`; export-only logical bytes có số đo, C8 |
| End-to-end benchmark Colab CPU | Partial | Historical session receipts, C6/C9; chưa chứng minh đồng nhất môi trường, full coverage |
| Compile tạo figures/tables | Kiểm chứng bằng build sạch | Python code cells C1–C9; CI phải thực thi và kiểm tra outputs trước upload |

API wait totals cần frozen event coverage khớp checksum và pairing. Không cộng historical summary tích lũy, không lấy summary mới nhất làm bằng chứng đã sửa; combined không có wait totals, effective throughput không khả dụng. Thiếu phép đo không đồng nghĩa giá trị bằng zero.

Các lỗi terminal `not_found` vẫn hiện trong mẫu số. `no_tex` là source hợp lệ không có TeX, không phải tải TeX thành công. Distributions biên không có khóa version để ghép cặp; không suy correlation hoặc tỷ lệ figure removal. Quan sát khác biệt giữa range chưa chứng minh nguyên nhân từ API, network hay thành viên.

Ưu tiên tiếp theo: đưa bản vá Plain TeX và regression tests vào review riêng; kiểm tra bootstrap module/commit sớm trên checkout độc lập; thiết kế audit reference metadata, matched source cohorts và benchmark đầy đủ (CPU/RAM, runtime, peak disk, final tree). Những phép đo mới cần người vận hành phê duyệt quy trình và bằng chứng riêng, không sửa snapshot này. Không đồng bộ lại M2/M3/E1/E2/E3 chỉ vì local recovery thêm hai source.
