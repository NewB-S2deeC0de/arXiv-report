# Tiếp nhận supplemental đã review

Runtime handoff: arXiv `fe3499b97d0f90611201c613007af2e00a699fa6` (PR #63). Producer frozen M1 `768f065a270df66f0272be53da6ec561fa55cab3`, M2 `1f1ee64f3b7f349075b0221e109791749f60971e`; oracle report `8bad0177dc906b535091e6f7bb00661224b91506`. Không sửa fixtures M1/M2 để nhận dữ liệu mới.

1. Operator xác nhận mọi writer đã dừng, preflight/freeze/config binding hợp lệ. Review partial inventory và readback bằng notebook đã review.
2. Reviewer nhận **độc lập** map 14 SHA-256 từ receipt Cell 9–10. Không hash thư mục vừa copy rồi coi đó là expected oracle.
3. Sau review, copy đúng 14 public files vào `data/supplemental/`, thêm `data/supplemental-receipt.json` với schema `{"schema_version":1,"reviewed_producer_commit":"fe3499b97d0f90611201c613007af2e00a699fa6","files":{"summary.json":"<independent SHA256>","...":"..."}}`. Map phải chứa đúng 14 tên public/hash 64 hex. Không copy snapshot `audit.json`, `publications.csv` hoặc `complete.json`.
4. Chạy `python scripts/validate_supplemental_inputs.py`, `python -m pytest -q`, `python scripts/build_report.py`, negative builds và browser smoke. Review receipt/data mới trong PR, không tự merge/deploy.

Không có receipt/payload là pending hợp lệ. Có payload thiếu receipt, hash/schema/producer sai, synthetic production flag, thiếu population, partial có complete total hoặc scope sai đều fail build. Tables/figures được tính tại build từ aggregates validated, không chạy pipeline production.

Projection 20.000 publication được chuẩn bị riêng bằng `supplemental_deadline.projection` trong code repo, từ verified snapshot và marker SHA độc lập. Fields chỉ có arXiv ID, range và coverage counters. Manifest ghi `prepared_for_review_not_released`. **Chưa tiếp nhận/phát hành projection trong book này.** Khi có artifact, chạy `python scripts/validate_supplemental_projection.py --projection PATH --expected-sha256 HASH`; lệnh chỉ validate, không copy/publish. Kiểm tra đủ đúng 20.000 ID duy nhất, range assignment, counters và joint coverage. Phát hành projection/benchmark cần review dữ liệu riêng; chưa có evidence thì giữ unavailable.
