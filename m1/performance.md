---
kernelspec:
  name: python3
  display_name: Python 3
---

# Hiệu năng và bằng chứng đo

45 session gồm cả recovery. Tổng wall quan sát khoảng 61,82 giờ có thể chồng lấn; khoảng lịch 9,04 ngày gồm cả nghỉ. Tám session incomplete làm mean active time/paper không khả dụng. Không lấy partial wall chia 20.000 hay trừ API wait để tạo throughput.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/m1_report.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import m1_report as report
```

```{code-cell} python
:tags: [hide-input]
report.performance()
```

Observed span trung bình 38,80 phút/paper gồm thời gian chờ và overlap giữa worker. Discovery span là tổng khoảng event trong từng session, không phải exclusive CPU time.

RSS peak quan sát khoảng 455,94 MiB; weighted mean khoảng 329,34 MiB trên 127.496,35 sampled seconds. Đây là process RSS lấy mẫu, có thể bỏ lỡ spike và không phải bộ nhớ đồng thời toàn hệ thống. Group weighted mean dùng thời lượng mẫu, không lấy trung bình bốn mean.

Disk peak khoảng 4,42 GB chỉ thuộc touched paths từng runtime; group lấy max quan sát, không cộng peak. Export logical size 161,76 MB chỉ gồm export files. Full output tree vẫn chưa đo; không dùng report-only tree để thay thế.

Colab CPU là testbed đề bài yêu cầu. Snapshot lịch sử không chứng minh mọi session có cùng CPU/RAM hoặc một benchmark end-to-end đầy đủ. API wait không có combined total; coverage theo range chưa đủ thì giữ unavailable, không thay bằng zero hoặc cộng summary tích lũy.
