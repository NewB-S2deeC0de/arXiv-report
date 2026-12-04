---
kernelspec:
  name: python3
  display_name: Python 3
---

# Supplemental evidence và trạng thái tiếp nhận

Trang này bổ sung evidence cho M1/M2, giữ nguyên 12 + 12 file frozen và các kết luận đã xác minh. Handoff production đã được tiếp nhận qua 14 SHA-256 độc lập; storage giữ trạng thái partial trên bốn range. Projection tối giản theo ID đã được cho phép phát hành riêng; xem trang tra cứu bên dưới. Khi chưa có handoff cùng 14 hash độc lập được review, book vẫn build từ frozen baseline và hiển thị các khoảng trống. Handoff được khai báo nhưng sai hash/schema/lineage phải làm build thất bại.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/validate_supplemental_inputs.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import supplemental_report
supplemental_report.render()
```

## Cách diễn giải

Coverage toàn bộ cohort frozen không đồng nghĩa storage đã scan đầy đủ. Storage **partial** giữ complete logical bytes null; observed bytes là lower bound trong scope đã duyệt. Direct stat chỉ cho logical size của regular file tại thời điểm quan sát; không cộng vào lower bound, không coi `_parts` là kích thước file. Recovery, selected export và historical declarations có scope riêng.

Projection theo arXiv ID chỉ được tạo từ các dòng coverage đã verify trong snapshot private, gồm ID/range và counters; không suy ra ID hoặc cặp version counts từ marginal histograms. Projection đã được nghiệm thu theo đúng ID và được operator cho phép phát hành riêng. Không đưa raw text, BibTeX, log, đường dẫn Drive hoặc private audit vào public book.

Benchmark CPU cohort nhỏ là thí nghiệm riêng, không thay thế historical runtime. Parser chỉ chạy trên bản sao isolated với deadline và scope staging/output/Drive sync minh bạch. Không có live crawler benchmark hoặc suy rộng runtime của 20.000 publication từ cohort nhỏ.

## Tái lập và review

Xem [hướng dẫn supplemental](../docs/supplemental-inputs.md). [M1 hiệu năng](../m1/performance.md), [M1 giới hạn](../m1/limitations.md), [M1 tái lập](../m1/reproducibility.md), [M2 kết quả](m2-results.md), [M2 hiệu năng](m2-performance.md), [M2 giới hạn](m2-limitations.md) và [M2 tái lập](m2-reproducibility.md) giữ nguyên byte theo baseline, tiếp tục dùng đúng scope frozen.

Evidence mới, tách khỏi baseline: [CPU microbenchmark đã nghiệm thu](cpu-microbenchmark.md) và [đối chiếu yêu cầu](../docs/requirements-audit.md). [Projection theo ID](m2-version-coverage.md) đã nghiệm thu private và được cho phép phát hành riêng.

Tra cứu projection: [Version coverage theo publication](m2-version-coverage.md). Trang lookup và CSV tối giản được operator cho phép đưa vào public repo; triển khai Pages chỉ diễn ra sau review/merge.
