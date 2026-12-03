# Báo cáo triển khai Milestone 2 để review

Ngày: **03/12/2026**, Asia/Ho_Chi_Minh. Repo **NewB-S2deeC0de/arXiv-report**, branch local **`feat/m2-report`**.

## Base / head và phạm vi

- Đã fetch/xác minh actual `origin/main`: **`3b90e039389e043029ea5ea155f585d3b1c481f6`**, trùng baseline bàn giao. Không reset/sửa main; tạo worktree riêng để bảo toàn thay đổi local có trước task.
- **Commit triển khai được kiểm thử:** `a2193432693bdecbc1e8a3f5440d53a56576a107`. File báo cáo này được thêm ở commit tài liệu sau cùng; SHA HEAD bàn giao được cung cấp trong phản hồi và qua `git rev-parse feat/m2-report`. Không thể nhúng SHA của chính commit chứa file vào file mà giữ nguyên SHA.
- Đã đọc toàn bộ `M2_CODEX_IMPLEMENTATION.md`. Không push, tạo PR, merge hoặc deploy trong task này. Không merge PR61 upstream.
- Không chạy/import parser, crawler hoặc matching; không đọc raw corpus/parsed tree, không sửa M2/M3/E1/E2/E3 freeze hoặc tạo metric mới để lấp gaps.

## Nguồn và đối chiếu code

[Rubric M2](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/parsing/) mở trực tiếp được ngày **03/12/2026**, gồm Requirement, Report Requirements và Grading Criteria. Website không cung cấp revision trong nội dung đã đọc; báo cáo ghi ngày truy cập, không suy một SHA rubric.

Đọc source đúng [parser baseline c1a6ca0](https://github.com/NewB-S2deeC0de/arXiv/tree/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540): README/docs/parsing, contract/adapter/gather/hierarchy/leaves/dedup/integration/pipeline/validation, các module standardization thật và parse_colab notebook. Đối chiếu [aggregator 1f1ee64](https://github.com/NewB-S2deeC0de/arXiv/tree/1f1ee64f3b7f349075b0221e109791749f60971e): common/manifest/preflight/metrics/publish/bootstrap, docs/dictionary/notebook và matching-e3-corpus config. Chỉ đọc Git objects/source, không thực thi pipeline.

Aggregator commit/dirty/module hashes và pin receipt được kiểm tra trong validator; source expectations được trích độc lập từ Git revision đã pin, không lấy làm kỳ vọng từ các file handoff vừa copy. Không coi aggregator SHA là SHA của mọi historical parser session. PR61 được ghi còn mở tại thời điểm bàn giao dữ liệu; quyết định merge độc lập task này.

## Import và checksum P0

Không thấy file oracle rời `m2_expected_sha256.json` trong input workspace. Đặc tả cho phép dùng nguyên JSON oracle Cell 8 nhúng trong tài liệu; đã lưu bộ đó tại `tests/fixtures/m2_expected_sha256.json`, không tính oracle từ handoff. Đã xác minh **trước import**, copy nguyên bytes vào `data/m2/`, kiểm lại sau copy và trong validation/tests/kernel.

| Relative file | Bytes | SHA256 độc lập |
|---|---:|---|
| distributions.json | 565194 | PASS |
| metric_dictionary.md | 8869 | PASS |
| per_range/2024-10_23025_to_2024-11_03798/distributions.json | 284391 | PASS |
| per_range/2024-10_23025_to_2024-11_03798/summary.json | 3771 | PASS |
| per_range/2024-11_18799_to_2024-12_03847/distributions.json | 282940 | PASS |
| per_range/2024-11_18799_to_2024-12_03847/summary.json | 3760 | PASS |
| per_range/2025-04_02523_to_2025-04_07522/distributions.json | 279763 | PASS |
| per_range/2025-04_02523_to_2025-04_07522/summary.json | 3768 | PASS |
| per_range/2025-05_05666_to_2025-05_10665/distributions.json | 275624 | PASS |
| per_range/2025-05_05666_to_2025-05_10665/summary.json | 3762 | PASS |
| provenance.json | 8926 | PASS |
| summary.json | 2614 | PASS |

**12/12 PASS; tổng chính xác 1.723.382 bytes** (dưới 10 MB). Byte-identical với thư mục handoff người dùng cung cấp; không format/round lại JSON. Chỉ commit một bản ở data/m2, không commit lại original handoff hoặc tài liệu giao việc. Không yêu cầu private audit/complete/raw tables làm input cho book.

## Files thay đổi

- `data/m2/` — đúng 12 public inputs.
- `scripts/validate_m2_inputs.py` — validator riêng; strict JSON/duplicate/nonfinite/numeric types, whitelist/symlink/privacy, schema/taxonomy, cohorts, counts/ratios, exact weighted histograms/Type-7 quantiles, combined reconciliation và provenance/source/release evidence.
- `tests/fixtures/{m2_expected_sha256,m2_source_expectations,m2_baseline}.json`, `tests/test_m2.py` — oracle độc lập và tests M2, gồm M1 byte invariance.
- `scripts/m2_report.py` — render số liệu từ validated handoff, không expand histograms hoặc ghép marginal arrays.
- `m2/overview.md` và `m2/m2-{methodology,standardization,results,performance,limitations,reproducibility}.md` — bảy trang M2 tiếng Việt, ví dụ synthetic tách khỏi dữ liệu thực, rubric mapping và scope gaps.
- `myst.yml`, `index.md` — thêm TOC/status M2, giữ project ID/theme/BASE_URL và toàn bộ thứ tự/routes M1.
- `scripts/build_report.py`, `scripts/browser_smoke.py`, `.github/workflows/deploy.yml` — bổ sung M2 gates vào build/browser/CI chung; không thay semantics M1. PR chỉ preview artifact, deploy vẫn main-only sau mọi gate.
- `scripts/smoke_m2_html.py`, `scripts/check_negative_m2_build.py` — kiểm chapter-specific outputs/routes/sentinel và negative M2 trong temp copies.
- `README.md`, `M2_IMPLEMENTATION_REPORT.md` — thêm hướng dẫn full-book và báo cáo review, giữ tài liệu M1.

Không đổi `m1/`, `data/m1/`, validator/rendering/HTML smoke/negative M1, `tests/test_m1.py`, npm lock/CLI/Python requirements hoặc theme pin. Shared build chỉ thêm validate/smoke M2; shared browser thêm route/ID/table-scroll checks M2. Supplemental smoke kiểm **riêng** M1 output counts để M2 outputs không che mất regression M1.

## Baseline và diễn giải

- Assigned/processed/missing coverage **20.000 / 20.000 / 0**; **18.078 paper có elements**.
- Observed versions **32.936**: **30.043 parsed**, **2.220 empty**, **223 partial**, **327 failed**, **123 missing**, **0 pending**. Gather failed **205** là subset failed. Parse rate **0,9121629827544329**.
- Include_partial=true ở cả bốn range. Parsed là finalized tree đã xuất, không phải mọi version đã sạch hoàn toàn. Exact historical version-key membership unavailable.
- Element occurrences before **17.513.522**, unique rows after **13.762.757**, removed **3.750.765**, savings **21,4163947%**. Hierarchy **17.483.479 edges**.
- BibTeX **1.019.509 before / 897.170 after**, **120.875 duplicates**, **1.464 unexportable**, **1.464 unresolved**; không cộng overlapping counters thành một partition giả.
- Unresolved citation keys summed per publication **433.939**; conflicting records/fields **3.832 / 5.510**. Không có citation-occurrence denominator để tạo accuracy percentage.
- Observed invocation elapsed sum **75.281,923 s**; highest observed process peak **3.447.087.104 bytes** (~3,21 GiB); present core **1.204.180.182 bytes** (~1,204 GB decimal).
- Khoảng **754 s** aggregator elapsed và **286.248.960 bytes ending RSS** thuộc công cụ tổng hợp, không parser benchmark và không phải peak RSS của aggregator.

Provenance xác nhận exact three tables + manifest SHA match release member inputs `e1-d7bb40a`, receipt SHA `364ae3c45ae01d2fb469d333ab87e1f392995105c97ef5a0bf423eb77e808f7a`. Không công bố member names/paths. Điều này không thay receipts từng run E2/E3 hoặc QC parser.

## Output / routes

**M2: 16 statistical tables, 9 generated figures**, bao phủ M2-C1…M2-C10. Results có 12 bảng/7 hình; performance có 4 bảng/2 hình. All statistics đọc từ data sau validation khi compile. Synthetic schema tables/Mermaid nằm trong methodology/standardization được ghi rõ illustrative, không tính là statistical evidence/QC.

M1 giữ **8 bảng/6 hình**. Tổng book **14 trang**, 4 trang executable, **24 bảng thống kê/15 hình**. Kernel sinh `M2_EXECUTION_VERIFIED:<uuid>` mới, smoke kiểm cùng sentinel trong executed output và generated page; cache cũ bị xóa trước build.

| Chương | Route giữ nguyên / thêm mới |
|---|---|
| Index | `/arXiv-report/` |
| M1 | `overview/`, `methodology/`, `results/`, `performance/`, `limitations/`, `reproducibility/` |
| M2 overview | `overview-1/` giữ link hiện hữu |
| M2 mới | `m2-methodology/`, `m2-standardization/`, `m2-results/`, `m2-performance/`, `m2-limitations/`, `m2-reproducibility/` |

M2 table HTML có scroll container/tabindex/region label; images có alt và caption n/units/source/scope. Weighted ECDF sử dụng bins + cumulative frequency/n, không expand hierarchy depth n=17.513.214 thành samples. Caption và nhãn tiếng Việt đã xem; status mapping/colorblind palette cố định.

## Kiểm thử / clean environment

Môi trường giữ pin M1: **Python 3.14.7, Node 22.16.0, npm 10.8.2, Jupyter Book 2.2.0 (MyST 1.14.0)**; matplotlib 3.11.2, pandas 3.1.2, numpy 2.5.5, Jupyter server 2.21.1, ipykernel 7.4.0, Selenium 4.54.0. Chromium/ChromeDriver local **157.0.8103.50**. Không cài dependency parser/crawler; không thêm nâng cấp dependency.

| Check thực tế | Kết quả |
|---|---|
| Validator M1 và validator M2 | PASS / 0; hashes/cohorts/source/lineage/baseline |
| `python -m pytest -q` | **92 passed** / 0, gồm 32 M1 và 60 M2 |
| M1 pages/data so base bằng git object bytes | PASS; không có diff |
| Copy handoff source vs data/m2 | 12 byte-identical / PASS |
| Clean execution + HTML smoke | 14 pages, M1 8/6, M2 16/9, all IDs/sentinel/routes/assets; kết quả cuối ghi dưới |
| M1 negative script nguyên trạng | Missing/corrupt: prebuild/direct build đều bị chặn **exit 1/1**, harness exit 0 |
| M2 negative script | Missing/corrupt: prebuild/direct build đều bị chặn **exit 1/1**, harness exit 0 |
| Browser smoke | M1/M2 results/performance ở 1440px và 390px, loaded images/alt/IDs/table-scroll/route/base-path/no overflow/no severe console errors PASS / 0 |
| `python -m compileall -q scripts tests` | PASS / 0 |
| `git diff --check` | PASS / 0 |

Các test schema/privacy/histogram chỉ mutate synthetic/temp data. Có test numeric lookalike **2024.12345 là số hợp lệ**, còn paper-ID string bị chặn; bool-as-count, missing/null/zero, NaN/duplicate, frequency/quantile/cohort/release mismatch đều fail. Test 20 triệu histogram observations chỉ dùng hai frequency pairs, không allocate samples.

Quy trình clean clone của commit triển khai: không `_build`, không `node_modules`, không virtualenv; tạo venv mới, `pip install -r requirements-report.txt`, `npm ci`, rồi tuần tự:

```bash
python scripts/validate_m1_inputs.py
python scripts/validate_m2_inputs.py
python -m pytest -q
python scripts/build_report.py
python scripts/check_negative_build.py
python scripts/check_negative_m2_build.py
python scripts/browser_smoke.py
python -m compileall -q scripts tests
git diff --check
```

Build thực tế dùng `--html --execute --execute-parallel 1 --strict`, Agg, clean `_build` và base URL hiện tại. CLI bỏ source code khỏi executed-cache notebooks; smoke nhận chapter bằng generated table IDs, kiểm riêng output counts thay vì suy từ source text hoặc tổng img count. Các lần build đầu đã phát hiện/sửa chính smoke classifier; chỉ kết quả clean suite cuối được dùng làm acceptance.

Artifact review ở `_build/html` trong clean checkout; chạy `python scripts/serve_report.py` từ đó, mở `http://localhost:8000/arXiv-report/`. Không kết luận assets qua `file://`. Screenshots cục bộ: `/tmp/book-m2-results-390.png`, `/tmp/book-m2-results-1440.png`, `/tmp/book-m2-performance-390.png`, `/tmp/book-m2-performance-1440.png`; chart PNG trích để xem ở `/tmp/m2-figure-*.png`. Đây là review outputs, không commit ảnh chart tạo sẵn.

## Rubric / gaps còn lại

Mapping từng yêu cầu ở `m2/m2-limitations.md`: multi-file/hierarchy và standardization có implementation description; coverage/dedup có verified counts; structural consistency không phải semantic accuracy. Per-publication version coverage chỉ có distribution tổng hợp, không exact keyed detail. Official CPU Colab benchmark đầy đủ chưa được chứng minh.

Hai audit `not_present`, hai audit `not_checked`; tất cả audit-specific metrics null. M2 QC 120 case/protocol chưa verified; không dùng E1 matching labels thay parsing QC. E2/E3 run receipts unavailable dù input snapshot binding verified. Average RSS, complete end-to-end time, final full tree và disk peak null. Không suy throughput, đồng bộ hai source recovery hoặc nguyên nhân lệch cohort khi không có paired evidence.

Historical software khai báo Python 3.13.18/PyArrow 23.0.1 không chứng minh mọi session cùng hardware; report build Python 3.14.7 là môi trường khác có mục đích riêng. Frozen aggregate verification không phải audit toàn bộ raw source hoặc chạy lại parser.

Remote CI chưa chạy cho branch này vì chưa được yêu cầu push/tạo PR. Workflow đã giữ M1 gates và thêm M2; Pages deploy chỉ main qua mọi gate, PR chỉ preview. Không tuyên bố Pages mới hoặc full rubric compliance. Sau review: chủ repo quyết định push/PR, CI, merge và public Pages check bằng tác vụ riêng.


## Nghiệm thu local cuối

Clean clone của commit `a2193432693bdecbc1e8a3f5440d53a56576a107`, virtualenv mới và npm ci mới: **tất cả command trên exit 0**. Validator M1/M2 PASS; **92 passed (7,43 s)**; clean build thực thi cả bốn trang từ cache rỗng và tạo **14 trang**, smoke xác nhận riêng M1 **8 bảng/6 hình**, M2 **16 bảng/9 hình** cùng fresh sentinel. M1 và M2 negative cases missing/corrupt đều bị prebuild và direct kernel build chặn **exit 1/1**; hai harness exit 0. Browser smoke cuối PASS cả bốn trang dữ liệu ở **1440px/390px**, các routes, base-path assets, table IDs/scroll và loaded image alt; không severe console errors. Compileall/diff check PASS; clean clone vẫn git-clean sau chạy.

Final artifact: `/tmp/m2-book-clean-checkout/_build/html/`. Logs review local: `/tmp/m2-final-validation.log`, `/tmp/m2-final-tests.log`, `/tmp/m2-final-build.log`, `/tmp/m2-final-negative-m1.log`, `/tmp/m2-final-negative-m2.log`, `/tmp/m2-final-browser.log`. Không commit artifacts/logs/screenshots.

Commit tài liệu bàn giao chỉ thêm báo cáo này, không đổi implementation đã kiểm thử. Không có blocker triển khai local. Remote CI và final production acceptance vẫn pending review/push/PR/merge/deploy được cho phép riêng; không có hành động đó trong task.

## Sửa theo review 6d4d02a — 03/12/2026

P1-01 được xác nhận: test M1 invariance dùng immutable baseline `3b90e03`, trong khi Actions checkout mặc định depth=1 không bảo đảm có object đó. Workflow nay dùng **fetch-depth: 0** và chạy `git cat-file -e '3b90e039389e043029ea5ea155f585d3b1c481f6^{commit}'` trước cài đặt/tests. Không skip hoặc đổi baseline của test. Các kết quả full-clone local ở phần trước không được coi là bằng chứng checkout CI cũ hoạt động.

P3-01 được harden: contract chung kiểm từng primary/secondary table ID và từng figure alt prefix theo đúng trang, riêng static executed outputs và hydrated DOM. Browser chờ đúng hình mong đợi tải xong; hình không liên quan không bù được figure thiếu. Kiểm heading/overflow các trang narrative M2 ở desktop/mobile, kiểm console và HTTP error sau mỗi route; PR upload screenshots riêng. Không dùng pixel assertions.

Local unit/regression tests sau sửa: **100 passed** (92 cũ + 8 mới), exit 0; hai validators/hash snapshots PASS. Thêm targeted failures cho unrelated/replaced/removed/duplicate/unloaded figure và secondary table thiếu. Full build/negative/browser và remote CI của bản sửa đang được kiểm chứng; kết quả remote mới nhất được ghi ở PR, không đồng nhất với local acceptance trước đây.

EVIDENCE-01 giữ nguyên: không tạo supplemental per-paper metrics, không suy joint distribution/accuracy hoặc benchmark mới. Không sửa handoff/oracle, M1 pages/data hoặc upstream freeze. Không merge/deploy; verification Pages sau merge vẫn là bước phải được chủ repo cho phép riêng.

Remote run [47033190052](https://github.com/NewB-S2deeC0de/arXiv-report/actions/runs/47033190052) trên commit `3f85a7e` xác nhận checkout/baseline, validators, 100 tests, clean build và negative harnesses PASS. Browser gate mới phát hiện MyST dùng `text/plain` làm HTML alt, bỏ qua alt trong PNG metadata, nên DOM vẫn chứa tên object mặc định. Run này **FAILED ở browser**, không phải dữ liệu/checksum/P1; không ghi nhận nó là CI xanh. Renderer M2 đã đổi sang raw MIME bundle với caption đầy đủ ở cả text/plain và PNG metadata, giữ gate kiểm hình cụ thể. Có thêm regression test cho MIME alt; không sửa renderer M1 hoặc frozen inputs.

### Remote verification sau sửa review

[PR #2](https://github.com/NewB-S2deeC0de/arXiv-report/pull/2) mở vào main, không auto-merge. [Actions run 47033822599](https://github.com/NewB-S2deeC0de/arXiv-report/actions/runs/47033822599) trên code commit **`fe97325e9ab7095d213e49c2e21aac94d6de407e`** đã **SUCCESS** trên fresh runner: full checkout và immutable baseline diagnostic PASS, hai validators PASS, **101 tests PASS**, clean executed build PASS, M1/M2 negative harnesses PASS, exact-output browser smoke PASS. PR preview và browser screenshots đã upload; Upload Pages/deploy **SKIPPED**. Đây là remote evidence thật, bổ sung/thay thế trạng thái pending ở những phần lịch sử phía trên; run 47033190052 vẫn được giữ là failed, không che lịch sử.

M2 images hiện có descriptive alt thật trong hydrated DOM. Các kiểm tra exact output vẫn hoạt động khi thay chart bằng ảnh không liên quan hoặc bỏ secondary table. Không đổi figures/tables/cohorts/metrics nguồn. M1 pages/data/renderer và 12 M2 hashes vẫn nguyên; EVIDENCE-01 vẫn là gap, không có supplemental metric mới.

Commit cập nhật đoạn kết quả này chỉ thay tài liệu. Trạng thái CI của HEAD cuối được xác minh riêng và ghi trong mô tả PR/phản hồi bàn giao; không nhúng SHA của chính commit tài liệu vào file. Không merge/deploy; main workflow/Pages sau merge chỉ được chạy theo quyết định của chủ repo.
