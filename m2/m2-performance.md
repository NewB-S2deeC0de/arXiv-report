---
kernelspec:
  name: python3
  display_name: Python 3
---

# Hiệu năng và evidence M2

75.281,923 giây (20,91 giờ) là tổng **observed parser invocation elapsed** của bốn range. Không gọi đây là toàn bộ end-to-end wall time, calendar duration hay runtime nhóm chạy đồng thời. Không chia tổng này để tạo một benchmark mới khi resume/history chưa đầy đủ.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/m2_report.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import m2_report as report
```

## Thời gian và RAM

```{code-cell} python
:tags: [hide-input]
report.performance()
```

Per-paper coverage seconds có thể được giữ lại từ shards khi resume; tổng/mean của chúng không cùng scope với invocation elapsed. Peak RSS cao nhất 3.447.087.104 bytes, khoảng 3,21 GiB, là process peak; average RSS và RAM toàn hệ thống chưa đo. Không có bằng chứng mọi historical session dùng cùng hardware Colab.

## Storage, lineage và gaps

```{code-cell} python
:tags: [hide-input]
report.evidence()
```

Present core là 1.204.180.182 bytes, khoảng 1,204 GB decimal, gồm ba Parquet và coverage. Declared output/parts có thể gồm audit hiện không còn present; không coi khác biệt giữa hai cột là compression hoặc data reduction. Manifest, checkpoint, errors và audit không nằm trong core-size sum. Peak disk và final full tree unavailable.

Hai audit `not_present`; hai audit `not_checked`, chỉ có stat size, không có verified audit metrics. Exact member-input hashes chứng minh cùng snapshot đã pin cho downstream; không chứng minh mỗi run E2/E3 đã dùng nó đúng cách.

Aggregator chạy khoảng 754 giây và RSS cuối 286.248.960 bytes trong provenance thuộc công cụ tổng hợp, **không phải** benchmark parser hay aggregator peak RSS. Không dùng chúng thay các metric còn thiếu.
