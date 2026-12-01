# Báo cáo triển khai M1 để review

Ngày kiểm tra: 01/12/2026 (Asia/Ho_Chi_Minh). Phạm vi hoàn thành: triển khai báo cáo M1, không chứng nhận full rubric compliance.

## Branch, base và nguồn

- Branch: `feat/m1-report`; base/HEAD trước triển khai: `7777026aabe6214380114c8cad4b2d775446b8cd`. Commit triển khai xem `git log -1` trên branch; chưa push, chưa tạo PR hoặc merge.
- Đã đọc toàn bộ `M1_CODEX_IMPLEMENTATION.md`, đối chiếu [rubric hiện hành](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/crawling/) và tài liệu execution MyST/Jupyter Book.
- Đọc code thật từ revision crawler `768f065a270df66f0272be53da6ec561fa55cab3` trong provenance bằng `git show`, không checkout/sửa repo crawler. Bao gồm README, requirements, config, notebook chuẩn bị report, preflight và các module liên quan được giao.
- Nguồn chính thức: 12 file `m1-report-handoff/`, tổng **3.059.302 bytes**. Kiểm tra SHA-256 cố định trong tài liệu giao việc **trước triển khai: 12/12 PASS**. Copy nguyên bytes vào `data/m1/`; kiểm tra byte-identical sau triển khai PASS.
- Expected hashes đặt riêng ở `tests/fixtures/m1_expected_sha256.json`; không tạo expectation từ input vừa copy. Provenance đối chiếu 11 output hashes thực có, đúng bốn range/export và source revision; không giả định provenance tự hash.

## Thay đổi

| Files | Nội dung |
|---|---|
| `data/m1/` (12 files) | Handoff aggregate được khóa hash, không format/round lại |
| `scripts/validate_m1_inputs.py` | Whitelist/size/symlink, SHA-256, strict JSON, privacy, numeric types, denominator, provenance, oracle và sample/weighted means |
| `tests/fixtures/m1_expected_sha256.json`, `tests/test_m1.py` | Integrity và semantic tests, fixture tạm, missing/null/zero/NaN/type/privacy/scope |
| `scripts/m1_report.py` | Tạo bảng/figure trực tiếp từ snapshot đã validate; không import crawler |
| `m1/overview.md`, `methodology.md`, `results.md`, `performance.md`, `limitations.md`, `reproducibility.md` | Nội dung M1, executable cells, case recovery có giới hạn bằng chứng, rubric mapping và hướng dẫn tái tạo |
| `myst.yml`, `index.md` | TOC M1 và trạng thái; giữ project ID, M2, book-theme; khóa theme cùng họ ở immutable commit |
| `package.json`, `package-lock.json`, `requirements-report.txt` | CLI/Python dependency pin; Node 22.16.0 cục bộ vì CLI cần Node >=22 |
| `scripts/build_report.py`, `smoke_m1_html.py`, `check_negative_build.py`, `browser_smoke.py`, `serve_report.py` | Build sạch, execution/HTML gate, negative build, browser desktop/mobile và preview base path |
| `.github/workflows/deploy.yml` | PR build-only; validation/tests/execution/negative/browser trước upload; chỉ deploy push main, quyền Pages riêng job deploy |
| `README.md`, `M1_IMPLEMENTATION_REPORT.md` | Tái tạo và bàn giao review |

Hai input người dùng cung cấp ban đầu (`M1_CODEX_IMPLEMENTATION.md`, `m1-report-handoff/`) giữ nguyên, không đưa vào commit triển khai. Không thêm raw corpus/audit/checkpoint/API key; `_build` và virtualenv không commit. Không sửa M2/M3, crawler hoặc E1/E2/E3, không chạy benchmark/crawl mới.

## Baseline và outputs

- Assigned/exported/discovery: **20.000/20.000/20.000**; metadata **32.936/32.936**.
- Source: **30.594 succeeded**, **2.223 no_tex**, **119 not_found**; coverage **99,638693%**, TeX **92,889240%**.
- References: **32.909 succeeded / 32.936**, **27 not_found**; snapshot success **99,918023%**.
- **45 session**, **8 incomplete**, mean active seconds/paper null. RSS sampled peak **478.089.216 bytes**, weighted mean **345.339.637,655 bytes**. Touched-path disk peak **4.420.495.884 bytes**; export-only **161.764.597 bytes**; full final tree null.
- C1 coverage; C2 stage panels; C3 bốn range/source breakdown; C4 size ECDF/mean/quantile/zero; C5 version references và paper union; C6 time; C7 RSS; C8 disk scopes; C9 evidence/gaps.
- **8 bảng thống kê, 6 figure**, sinh từ **6 code cells** trên hai trang executable. C2 là figure, các ID còn lại có bảng; không có ảnh chart tạo sẵn trong source. C4 chứa ba ECDF mẫu biên riêng; không ghép cặp arrays.

## Kiểm thử thực tế

Môi trường: Python **3.14.7**, Node **22.16.0**, npm **10.8.2**, Jupyter Book **2.2.0** (bundled MyST 1.14.0). Matplotlib **3.11.2**, pandas **3.1.2**, ipykernel **7.4.0**, Jupyter server **2.21.1**; toàn bộ transitive dependencies khóa trong requirements. Chromium/ChromeDriver local **157.0.8103.50**.

| Lệnh/check | Kết quả / exit |
|---|---|
| `python scripts/validate_m1_inputs.py` | PASS 12 hashes, provenance, baseline, samples / 0 |
| `python -m pytest -q` | **32 passed** / 0 |
| `jupyter-book build --help` | Có `--html`, `--execute`, `--strict`, `--execute-parallel` / 0 |
| `python scripts/build_report.py` | Build sạch + execution + HTML smoke / 0 |
| `python scripts/check_negative_build.py` | Missing/corrupt đều bị prebuild và direct kernel build chặn: **1/1** cho từng case; harness / 0 |
| `python scripts/browser_smoke.py` | DOM bảng/hình, assets, index/M1/M2; 1440px và 390px không tràn ngang toàn trang, không severe console error / 0 |
| DejaVu Sans glyph check | Không thiếu ký tự tiếng Việt đã dùng |
| `python -m compileall -q scripts tests` | PASS / 0 |
| `git diff --check` | PASS / 0 |
| M2 so với base | Byte-identical |
| `data/m1` so với handoff ban đầu | Byte-identical 12/12 |

Build wrapper xóa `_build`, validate, đặt Agg/base URL, thực thi CLI đã pin và kiểm tra execution outputs/HTML. Có dấu `M1_EXECUTION_VERIFIED`; tất cả notebook output là mới tạo trong build. PNG được render trực tiếp trong cell bằng buffer để hoạt động với Agg, không gọi interactive `show()` rồi mất figure. HTML static MyST chứa serialized page data rồi hydrate; smoke kiểm tra cả notebook outputs lẫn DOM thật bằng Chromium.

Artifact review: `_build/html/index.html` cùng các route `overview/`, `methodology/`, `results/`, `performance/`, `limitations/`, `reproducibility/`; M2 là `overview-1/`. Dùng `python scripts/serve_report.py`, mở `http://localhost:8000/arXiv-report/`. Không mở HTML qua `file://` để kết luận assets/base URL.

Kiểm tra clean environment: bản sao riêng không `_build`, `node_modules`, virtualenv hay output cache; tạo virtualenv mới, `pip install -r requirements-report.txt`, `npm ci`, chạy 32 tests và build có execution. Kết quả được chốt ở ghi chú nghiệm thu cuối file.

## CI, PR và Pages

Workflow đã cấu hình nhưng **remote CI chưa chạy** vì chưa push/tạo PR; không tuyên bố CI đã xanh. PR chỉ upload preview artifact. Job deploy chỉ chạy sau build PASS khi push `main`, có Pages environment/concurrency và quyền tối thiểu. Browser CI dùng Chrome stable + matching driver (khác pin thư viện tính toán).

Không merge/publish trong task này. Chưa có URL PR. Pages dự kiến: https://newb-s2deec0de.github.io/arXiv-report/ — **chưa xác nhận deployment mới**. Reviewer cần chạy CI trên PR, duyệt merge, sau đó kiểm tra Actions/Pages public.

## Giới hạn còn tồn tại và follow-up

- Chưa có benchmark end-to-end CPU Colab đầy đủ/đồng nhất môi trường. Partial session wall có overlap; không chia partial total thành throughput/mean active time.
- API wait event coverage thiếu; combined không có wait totals, không suy effective throughput.
- Chưa đo matched-cohort figure-only reduction, accuracy/completeness metadata từng reference, full-system peak RSS/disk hoặc final full data tree size.
- Số version scheduled không độc lập chứng minh đã lấy mọi revision lịch sử. S2 version correspondence chưa xác minh; union/legacy khác version distribution.
- Recovery Plain TeX là ghi nhận vận hành trong tài liệu giao việc; handoff aggregate không chứa raw payload/log để audit lại. Chưa có bằng chứng patch đã merge upstream hoặc audit toàn bộ raw corpus.
- Snapshot cuối là operator-attested; completion marker không cryptographically bind export. Handoff không thay thế full-source audit.
- Build cần tải pinned theme/dependencies từ mạng; không cần network vào dataset/Drive. Hỗ trợ môi trường khác ngoài Linux/Python đã kiểm thử chưa được chứng minh.

Follow-up riêng: formalize Plain TeX regression patch; bootstrap checkout/module sớm; thiết kế audit/benchmark bổ sung có phê duyệt; chạy remote PR CI rồi Pages sau merge do chủ dự án review. Không thay đổi snapshot hoặc downstream artifacts để lấp gaps.

## Ghi chú nghiệm thu cuối

**PASS clean environment**: virtualenv mới + pip lock install + `npm ci` + **32 passed** + execution build/HTML smoke, tất cả exit **0**. Hai trang executable chạy lại từ cache rỗng, tổng 8 trang book được build. Không còn blocker triển khai local; remote CI/PR/deployment vẫn pending review.

Báo cáo/README hướng dẫn cách tái tạo, negative và browser checks. Local commit chỉ chứa triển khai; hai input người dùng ban đầu vẫn untracked nên working tree còn đúng hai mục đó. Không coi trạng thái này là sửa hoặc xóa handoff.
