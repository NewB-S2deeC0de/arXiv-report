# Tiếp nhận supplemental đã review

Runtime handoff: arXiv `fe3499b97d0f90611201c613007af2e00a699fa6` (PR #63). Producer frozen M1 `768f065a270df66f0272be53da6ec561fa55cab3`, M2 `1f1ee64f3b7f349075b0221e109791749f60971e`; oracle report `8bad0177dc906b535091e6f7bb00661224b91506`. Không sửa fixtures M1/M2 để nhận dữ liệu mới.

1. Operator xác nhận mọi writer đã dừng, preflight/freeze/config binding hợp lệ. Review partial inventory và readback bằng notebook đã review.
2. Reviewer nhận **độc lập** map 14 SHA-256 từ receipt Cell 9–10. Không hash thư mục vừa copy rồi coi đó là expected oracle.
3. Sau review, copy đúng 14 public files vào `data/supplemental/`, thêm `data/supplemental-receipt.json` với schema `{"schema_version":1,"reviewed_producer_commit":"fe3499b97d0f90611201c613007af2e00a699fa6","files":{"summary.json":"<independent SHA256>","...":"..."}}`. Map phải chứa đúng 14 tên public/hash 64 hex. Không copy snapshot `audit.json`, `publications.csv` hoặc `complete.json`.
4. Chạy `python scripts/validate_supplemental_inputs.py`, `python -m pytest -q`, `python scripts/build_report.py`, negative builds và browser smoke. Review receipt/data mới trong PR, không tự merge/deploy.

Không có receipt/payload là pending hợp lệ. Có payload thiếu receipt, hash/schema/producer sai, synthetic production flag, thiếu population, partial có complete total hoặc scope sai đều fail build. Tables/figures được tính tại build từ aggregates validated, không chạy pipeline production.

Projection 20.000 publication được chuẩn bị riêng bằng `supplemental_deadline.projection` trong code repo, từ verified snapshot và marker SHA độc lập. Fields chỉ có arXiv ID, range và coverage counters. Manifest ghi `prepared_for_review_not_released`. Manifest producer ghi nhận thời điểm chuẩn bị private. Projection sau đó đã được nghiệm thu, và operator đã cho phép đưa riêng CSV tối giản vào public repo; [release state và download](../m2/m2-version-coverage.md) được giữ riêng với private review receipt. Khi có artifact, chạy `python scripts/validate_supplemental_projection.py --projection PATH --expected-sha256 HASH`; lệnh chỉ validate, không copy/publish. Kiểm tra đủ đúng 20.000 ID duy nhất, range assignment, counters và joint coverage. Phát hành projection/benchmark cần review dữ liệu riêng; chưa có evidence thì giữ unavailable.

## Handoff production đã tiếp nhận

Bộ 14 public files hiện có đã được đối chiếu với map checksum từ snapshot marker độc lập. SHA-256 của marker `75840f0d658bc671009ea8c2e4bdc9a67cfe6df337f507129dcb5764334056f3` cũng khớp metadata Google Drive. Receipt chỉ lấy map public; không lấy hash từ thư mục mới copy để tự tạo oracle. Validator xác nhận 20.000 publication, frozen lineage đúng revision, storage partial và covered_ranges=4. Không chạy lại scanner; các tổng complete/group direct-parsed vẫn null. Projection private-derived tối giản đã verify riêng và được cho phép phát hành, pin nguyên bytes SHA `dea7a59846e78f447c21627676ed158fb978ad26614509ed45fb8797f0380d45`. Không đưa private source CSV hoặc marker vào repo.
