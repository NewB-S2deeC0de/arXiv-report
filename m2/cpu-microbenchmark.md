---
kernelspec:
  name: python3
  display_name: Python 3
---

# CPU microbenchmark và nghiệm thu cuối

Đây là thí nghiệm riêng trên Colab CPU-only do operator thực hiện. Nó **không thay đổi historical M2 metrics**, không đại diện 20.000 publication và không được suy rộng thành runtime/dung lượng của toàn dataset. Không chạy lại crawler, parser hoặc scanner khi build báo cáo.

Lần đầu chọn 20 publication (5 mỗi range, seed 63) không hoàn tất staging trong budget 120 giây; không có coverage hoặc parser manifest hoàn chỉnh. Lần sau chọn 4 publication (1 mỗi range), cũng seed 63 và 1 worker, hoàn thành. **Cả bốn publication chỉ có một version**; đây không phải phép thử multi-version/cross-version dedup. Staging từ Drive sang SSD chiếm khoảng **92,38% wrapper wall** của lần thành công.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/validate_final_review.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import cpu_microbenchmark_report
cpu_microbenchmark_report.render()
```

## Scope, provenance và phần chưa đo

Archive private có SHA-256 `f67ed81768ced9829f68e344e23032a2a75d8d35694bc15e77e4a77c7a3504d5`, đối chiếu với metadata/readback Google Drive và từng file được giải nén. Nghiệm thu offline đã rehash 54 staged files, 5 output files có checksum trong parser manifest, kiểm tra row counts Parquet, coverage theo đúng ID, command/policy, cohort tái lập theo seed và tính lại resource metrics từ samples. Helper `83af6ab14090a144c3782e92ae4ffff0450221a2`, parser frozen `1f1ee64f3b7f349075b0221e109791749f60971e`.

Evidence CPU public chỉ gồm aggregate mới và hash commitments; projection coverage tối giản có release riêng bên dưới. ZIP, raw samples, private config/result, source text, audit, benchmark coverage theo ID, staging receipts và parser output đều không được công bố. Public CI kiểm tra SHA/schema/lineage/consistency của aggregate; replay toàn bộ nghiệm thu cần quyền truy cập evidence private. Receipt không phải cryptographic execution attestation hay chứng nhận semantic accuracy.

Wrapper wall gồm local staging/parser/monitoring, không gồm setup, tải source lịch sử hoặc đồng bộ Drive sau run. Parser invocation elapsed trong manifest và per-publication coverage seconds không cùng scope với wrapper. Chưa có phép đo parser-only E2E độc lập vừa loại staging vừa bao hết finalization; không tự gọi phần wall còn lại là parser-only runtime. Phần còn lại của wall ngoài staging đã gồm parser/overhead; không cộng các thành phần lần nữa. Output tree 10,37 MB của sample có parts/audit/metadata; ba Parquet standardized chỉ 128.219 bytes. Không dùng số nhỏ này thay full-corpus final storage. Failed run giữ các field chưa đo là null.

Projection 20.000 publication đã được nghiệm thu private: đủ ID/range, exact hash đã cung cấp trước, và 160.000 so sánh counter theo đúng ID với source CSV/ sealed audit. Không chỉ khớp aggregate. Riêng CSV tối giản không timing/raw content đã được operator cho phép phát hành: xem [bảng tra cứu và download theo ID](m2-version-coverage.md). Receipt private ở trên giữ nguyên; release state được kiểm riêng bằng SHA gốc, không coi chấp thuận release là một lần nghiệm thu dữ liệu mới. Xem [đối chiếu yêu cầu và metrics còn thiếu](../docs/requirements-audit.md), [historical M2](m2-performance.md) và [supplemental frozen coverage/storage](supplemental-evidence.md).
