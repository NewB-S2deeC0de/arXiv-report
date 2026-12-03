# Freeze, provenance và tái tạo M2

## Handoff chính thức

Book dùng đúng 12 file trong `data/m2/`, tổng **1.723.382 bytes**. Checksum kỳ vọng độc lập từ Cell 8 được lưu riêng tại `tests/fixtures/m2_expected_sha256.json`; không tính oracle mới từ data copy. Hash được kiểm trước import, sau copy, trước build, trong tests và trong executable kernel. Không format/round JSON nguồn.

Aggregator revision [1f1ee64f3b7f349075b0221e109791749f60971e](https://github.com/NewB-S2deeC0de/arXiv/tree/1f1ee64f3b7f349075b0221e109791749f60971e), dirty=false, Python 3.13.18, PyArrow 23.0.1, ijson 3.4.0.post0/yajl2_c. Validator đối chiếu module SHA, dictionary SHA, policy/schema, bốn range và exact member-input hash bindings lấy từ source revision đã pin. Không dùng revision aggregator để gán SHA cho mọi historical parser session.

Release pin receipt SHA256 `364ae3c45ae01d2fb469d333ab87e1f392995105c97ef5a0bf423eb77e808f7a` gắn với config E3. Handoff xác nhận exact three tables + manifest, không có raw corpus hoặc E2/E3 execution receipts. Các histogram là exact frequencies; quantiles dùng linear Type 7 và ECDF dùng cumulative counts, không expand hàng triệu occurrences.

## Build cùng book M1

Giữ Python 3.14.7, Node 22.16.0, npm 10.8.2, Jupyter Book 2.2.0, Python requirements và book-theme đã pin. Không cài parser/crawler để build.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-report.txt
npm ci
python scripts/validate_m1_inputs.py
python scripts/validate_m2_inputs.py
python -m pytest -q
python scripts/build_report.py
python scripts/check_negative_build.py
python scripts/check_negative_m2_build.py
python scripts/browser_smoke.py
python scripts/serve_report.py
```

Build wrapper xóa `_build`, chạy `--html --execute --execute-parallel 1 --strict` với Agg, rồi smoke M1/M2 outputs. Artifact `_build/html`, preview tại `http://localhost:8000/arXiv-report/`. M1 routes giữ nguyên; M2 overview giữ `overview-1/`, trang mới có basename `m2-*` tránh collision.

M2 negative builds dùng temporary copies của inputs, không mutate data thật. CI cần dependency/theme network nhưng không cần dataset network, Drive credentials hoặc pipeline imports. Null hiển thị “Chưa đủ bằng chứng”, zero giữ nguyên; privacy scan kiểm JSON strings/keys và Markdown, không nhầm số thực thành paper ID.

Hướng dẫn parser ở [README baseline](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/README.md), [docs/parsing](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/docs/parsing.md), [notebook parse_colab](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/notebooks/parse_colab.ipynb). Đây là nguồn tham khảo implementation; không chạy các lệnh parser để tái tạo book.

PR chuẩn bị dữ liệu [#61](https://github.com/NewB-S2deeC0de/arXiv/pull/61) được ghi còn mở tại thời điểm bàn giao; quyết định merge thuộc chủ repo và độc lập task này. Build local không chứng minh remote CI hoặc deployment đã thành công. Pages hiện hữu và các gate M1 được bảo toàn; PR preview không deploy, chỉ main qua mọi gate mới có thể deploy sau khi được review/merge riêng.
