---
kernelspec:
  name: python3
  display_name: Python 3
---

# Version coverage theo publication

Trang này trình bày projection tối giản đã nghiệm thu theo đúng arXiv ID. CSV gồm đúng ID/range và tám count, không timing, raw text, BibTeX, logs, credentials hoặc private audit. Trạng thái release được ghi riêng, không sửa private review provenance đã freeze.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/validate_version_coverage.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import version_coverage_report
version_coverage_report.render()
```

Bảng tra cứu tải cùng file CSV đã pin hash, kiểm lại SHA-256 trong browser trước khi hiển thị. Có thể tìm ID hoặc prefix, lọc theo range và chuyển trang; tối đa 50 dòng được render cùng lúc. Download chứa đầy đủ 20.000 dòng với nguyên bytes/newline của projection đã review. Không suy semantic accuracy hoặc exact historical version membership từ count.

Nếu browser không chạy JavaScript, dùng CSV download và các tổng theo range ở trên. Historical runtime/RAM/full-storage, semantic QC và các giới hạn khác vẫn giữ ở [đối chiếu yêu cầu](../docs/requirements-audit.md), [M2 limitations](m2-limitations.md), [CPU microbenchmark](cpu-microbenchmark.md) và [supplemental evidence](supplemental-evidence.md).
