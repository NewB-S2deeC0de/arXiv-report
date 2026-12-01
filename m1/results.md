---
kernelspec:
  name: python3
  display_name: Python 3
---

# Kết quả thu thập

20.000 ID có metadata xuất được, nhưng không phải mọi version đều có TeX. Mỗi bảng dưới đây đọc snapshot đã khóa checksum trước khi tính toán; các stage dùng mẫu số riêng.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/m1_report.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import m1_report as report
```

## Coverage và so sánh range

```{code-cell} python
:tags: [hide-input]
report.coverage()
```

Source coverage 99,64% gồm `no_tex`; TeX thực sự đạt 92,89%. Có 119 version source `not_found` và 27 reference snapshot `not_found`, đều giữ trong mẫu số. Không còn pending/running trong snapshot. Khác biệt giữa các range là kết quả quan sát; chưa có logs để quy nguyên nhân hay xếp hạng người thực hiện.

## Kích thước source

```{code-cell} python
:tags: [hide-input]
report.sizes()
```

Các ECDF giữ cả zero; trục symlog tuyến tính gần zero, logarithmic ngoài ngưỡng 0,001 MB. Mean lấy từ summary, quantile lấy từ mẫu thật. `unpacked_bytes` gồm toàn bộ nội dung giải nén; `kept_bytes` chỉ giữ `.tex`/`.bib`, loại cả tài nguyên ngoài hình. Ba distribution là mẫu biên, không có khóa ghép cặp: chưa thể tính mức giảm figure-only trên matched cohort hoặc correlation giữa kích thước.

## References

```{code-cell} python
:tags: [hide-input]
report.references()
```

Mean paper union khoảng 40,31 entries trên 19.985 paper có snapshot; mean version khoảng 43,23 trên 32.909 snapshot thành công. Hai cohort khác nhau nên không thay thế nhau. Union gộp snapshot thành công, hỗ trợ cả legacy; zero đo được khác missing. 377.259 cặp citing-paper/reference-arXiv đã dedup không phải tổng bibliography entries. Query success 99,92% không đo độ chính xác hoặc completeness metadata của từng reference; matching S2 với revision arXiv chưa xác minh.

Mã nguồn và định nghĩa: [metric dictionary](https://github.com/NewB-S2deeC0de/arXiv/blob/768f065a270df66f0272be53da6ec561fa55cab3/docs/m1-metric-dictionary.md).
