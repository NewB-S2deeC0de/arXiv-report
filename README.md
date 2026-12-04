# arXiv Project Report

Báo cáo Jupyter Book 2/MyST của dự án. M1 dùng đúng 12 aggregate files freeze trong `data/m1/`; không cần Drive, crawler, API key hoặc raw corpus. M2 dùng 12 file trong `data/m2/`, sinh M2-C1–C10 khi compile và công khai các gap audit/QC/benchmark.

Môi trường đã kiểm thử: Python **3.14.7**, Node **22.16.0**, npm **10.8.2**, Jupyter Book CLI **2.2.0**. Các dependency Python trực tiếp/gián tiếp khóa trong `requirements-report.txt`; CLI khóa trong `package-lock.json`. Không cài dependency crawler.

Từ checkout sạch:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-report.txt
npm ci
python scripts/validate_m1_inputs.py
python scripts/validate_m2_inputs.py
python -m pytest -q
python scripts/build_report.py
```

`build_report.py` xóa `_build`, validate trước build, chạy `jupyter-book build --html --execute --execute-parallel 1 --strict` với `MPLBACKEND=Agg`, `BASE_URL=/arXiv-report`, rồi kiểm tra HTML/asset và dấu hiệu execution. HTML ở `_build/html/`. Không commit output/cache hoặc ảnh sinh sẵn.

Preview đúng base path sau build:

```bash
python scripts/serve_report.py
```

Mở `http://localhost:8000/arXiv-report/`. Development có execution:

```bash
npx --no-install jupyter-book start --execute
```

CI chạy validation/tests/build trên PR, không deploy PR. Chỉ push `main` qua các gate mới được deploy Pages; workflow giữ `BASE_URL` theo tên repository. URL dự kiến: https://newb-s2deec0de.github.io/arXiv-report/ — chỉ xác nhận deployment sau khi Actions thành công.

Nguồn crawler, setup và cách chạy: [README đúng revision](https://github.com/NewB-S2deeC0de/arXiv/blob/768f065a270df66f0272be53da6ec561fa55cab3/README.md). Không chạy crawler để build book.

Kiểm tra bổ sung (negative build dùng bản sao tạm, không sửa input gốc):

```bash
python scripts/check_negative_build.py
python scripts/check_negative_m2_build.py
python scripts/browser_smoke.py
```

Browser smoke cần Chromium/Chrome và ChromeDriver tương thích trong PATH, hoặc `CHROME_PATH`/`CHROMEDRIVER_PATH`. CI cài cặp stable bằng setup-chrome, phiên bản browser không tham gia tính toán số liệu. Book-theme giữ nguyên họ theme và khóa commit `4c368fe4d6f73889e273b4e85a12dd7136fb50e4` trong `myst.yml`.

M2: [hướng dẫn tái tạo](m2/m2-reproducibility.md), [giới hạn](m2/m2-limitations.md). Validator M2 kiểm histogram có trọng số trực tiếp, không expand thành samples. M1 pages/data/validator/rendering và dependency pins giữ nguyên.

Version coverage: [trang tra cứu M2](m2/m2-version-coverage.md) dùng CSV tối giản đã pin SHA độc lập; 50 dòng/trang, có tải đầy đủ file. Release state ghi riêng trong `data/m2-version-coverage/release.json`; không sửa receipt nghiệm thu private.

```bash
python scripts/validate_supplemental_inputs.py
python scripts/validate_final_review.py
python scripts/validate_version_coverage.py
python scripts/check_negative_final_build.py
python scripts/check_negative_coverage_build.py
python scripts/check_negative_coverage_browser.py
```

`build_report.py` đóng gói CSV nguyên bytes vào `assets/coverage_by_publication.csv` và kiểm tra download SHA; preview đúng project base path bằng `serve_report.py`. Không publish CSV trước khi operator cho phép riêng.
