# Giới hạn và rubric mapping M2

Đối chiếu [rubric M2 chính thức](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/parsing/) ngày **03/12/2026**. “Verified” dưới đây chỉ đúng scope evidence; không chứng nhận full rubric compliance.

| Yêu cầu | Evidence hiện có | Scope / gap |
|---|---|---|
| Multi-file / hierarchy logic | Code baseline, phương pháp A1/A2/A3 | Có mô tả implementation; structural counts không chứng minh đúng compilation path hoặc mọi custom macro |
| Cleanup / math normalization | B1 code và ví dụ synthetic | Chưa có semantic QC receipt cho output thực tế |
| Reference extraction / merge / cite renaming | B2/B3 policy, BibTeX counters M2-C6 | Unresolved/conflicts riêng; audit-dependent detail unavailable, không suy accuracy từ presence |
| Parsing success rate | `coverage.counters` / `version_parse_rate`, M2-C1 | Parsed là finalized exported tree dưới include_partial=true; empty không phải failed |
| Version coverage từng publication | Exact histogram observed versions, M2-C2 | Chỉ aggregate distribution; không công bố per-paper coverage hoặc exact historical version-key set |
| Elements/entries before-after | Coverage/dedup + verified table counts, M2-C5/C6 | Element ratio gộp theo total counts; bibliography counters có scope/overlap riêng |
| Hierarchy correctness | FK/root/version/cycle/duplicate checks đã qua, M2-C4 | Structural consistency khác semantic accuracy; root-only version attribution unavailable |
| Runtime end-to-end và average | Invocation elapsed/average và coverage seconds, M2-C9 | Partial history/resume; complete end-to-end benchmark chưa có, không tự suy throughput |
| Maximum RAM | Observed process RSS peak, M2-C9 | Không phải full-system simultaneous RAM; average RSS unavailable |
| Final output storage | Present core và declared sizes, M2-C10 | Full final tree và disk peak chưa đo; audit stat không đồng nghĩa verified |
| Testbed CPU-only Colab | Historical software và provenance | Không chứng minh mọi session đồng nhất hardware hoặc official benchmark acceptance |
| Compile tạo charts/tables | Code cells và clean execution/browser checks | Kiểm chứng local; remote CI/deploy chỉ được xác nhận sau khi thật sự chạy |

Hai audit thiếu không có nghĩa hai bảng BibTeX thiếu. Hai audit present cũng chưa được verify; không đưa 30 GB audit vào report để lấp gaps. M2 semantic QC 120 case chưa có receipt/protocol được verify. E1 matching manual/auto cases không thay thế QC parser.

Exact SHA của ba bảng + manifest khớp member inputs đã pin cho release `e1-d7bb40a`; chưa có receipts từng run E2/E3. `fingerprints.input` hash sorted IDs, không bind toàn bộ source bytes. Provenance không cung cấp paired M1/M2 version keys; không quy lệch cohort cho hai source Plain TeX recovery sau freeze và không cập nhật M2/M3 vì lý do đó.

Nếu cần per-paper coverage, semantic QC, exact historical key audit hoặc benchmark đầy đủ, phải thiết kế artifact/receipt riêng được review và phê duyệt. Không chạy parser/crawler hoặc sửa snapshot để làm các metric thành đầy đủ trong task báo cáo này.
