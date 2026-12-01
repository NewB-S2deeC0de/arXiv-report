# Tái tạo báo cáo

## Dữ liệu freeze và lineage

Book đọc đúng 12 file trong `data/m1/`: summary, distributions, dictionary, provenance và hai JSON cho mỗi range. Tổng 3.059.302 bytes, SHA-256 kỳ vọng chép từ output Cell 8 trong tài liệu triển khai vào `tests/fixtures/m1_expected_sha256.json`, không tính expectation mới từ input. File được copy nguyên bytes, không reserialize/round. Validator kiểm tra whitelist, symlink, kích thước, hash, strict JSON, privacy, provenance/export IDs, counts/rates và sample/weighted mean.

Crawler revision: [768f065a270df66f0272be53da6ec561fa55cab3](https://github.com/NewB-S2deeC0de/arXiv/tree/768f065a270df66f0272be53da6ec561fa55cab3), dirty=false; snapshot tạo lúc 2026-12-01T16:01:16 UTC. Bốn export được chọn rõ ràng; không chọn theo mtime hay tên mới nhất. Hai range xuyên tháng dùng bound đã xác nhận. `provenance.output_checksums` khóa 11 file còn lại; provenance tự nó được khóa bằng expectation độc lập.

CI không cần Drive access. Không import audit, logs, raw source, checkpoint, runtime metrics hoặc dữ liệu downstream. Thay snapshot phải qua freeze/review/handoff mới, không sửa hash để che mismatch.

## Môi trường và lệnh

Dùng Python 3.14.7, Node 22.16.0, npm 10.8.2; Jupyter Book 2.2.0 qua npm lockfile. Python dependencies trực tiếp/gián tiếp trong `requirements-report.txt`, gồm Jupyter server, ipykernel, matplotlib/pandas và pytest. Font DejaVu Sans hỗ trợ tiếng Việt; backend Agg cho runner headless.

Từ repo root, sau khi tạo virtualenv và activate:

```bash
python -m pip install -r requirements-report.txt
npm ci
python scripts/validate_m1_inputs.py
python -m pytest -q
python scripts/build_report.py
python scripts/serve_report.py
```

Lệnh build wrapper xóa toàn bộ `_build`, thực thi code cells với `--html --execute --execute-parallel 1 --strict`, kiểm tra dấu hiệu lỗi và HTML. Không dùng output notebook cũ; validator còn chạy trong kernel trước render. Artifact là `_build/html`; preview tại `http://localhost:8000/arXiv-report/`. Lệnh development là `npx --no-install jupyter-book start --execute`.

[MyST execution](https://mystmd.org/guide/execute-notebooks) và [Jupyter Book execution](https://jupyterbook.org/stable/execution/execution/) mô tả `--execute`; CLI thực tế đã được đối chiếu `build --help`. [README crawler](https://github.com/NewB-S2deeC0de/arXiv/blob/768f065a270df66f0272be53da6ec561fa55cab3/README.md) là nơi hướng dẫn môi trường/chạy crawler. Report không import crawler hoặc đo lại corpus.

## Review và xuất bản

PR workflow chỉ build/test; Pages chỉ deploy khi push `main` và validation/build pass. [Repository báo cáo](https://github.com/NewB-S2deeC0de/arXiv-report) độc lập repo code. URL dự kiến [GitHub Pages](https://newb-s2deec0de.github.io/arXiv-report/) cần kiểm tra sau merge và Actions deploy; build local không chứng minh đã xuất bản.

Review phải phân biệt hoàn thành triển khai báo cáo với đáp ứng toàn bộ rubric. Các metric chưa đo nằm ở [hạn chế](limitations.md); không tự chạy benchmark/crawl để lấp chúng.

Kiểm tra bổ sung (negative build dùng bản sao tạm, không sửa input gốc):

```bash
python scripts/check_negative_build.py
python scripts/browser_smoke.py
```

Browser smoke cần Chromium/Chrome và ChromeDriver tương thích trong PATH, hoặc `CHROME_PATH`/`CHROMEDRIVER_PATH`. CI cài cặp stable bằng setup-chrome, phiên bản browser không tham gia tính toán số liệu. Book-theme giữ nguyên họ theme và khóa commit `4c368fe4d6f73889e273b4e85a12dd7136fb50e4` trong `myst.yml`.
