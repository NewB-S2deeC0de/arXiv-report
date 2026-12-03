---
kernelspec:
  name: python3
  display_name: Python 3
---

# Kết quả M2

Mọi số trong bảng/hình đọc từ handoff đã validate trước execution. R1–R4 theo thứ tự range trong bảng đầu; so sánh quan sát không quy nguyên nhân cho thành viên.

```{code-cell} python
:tags: [hide-input]
from pathlib import Path
import sys
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "scripts/m2_report.py").is_file())
sys.path.insert(0, str(root / "scripts"))
import m2_report as report
```

## Coverage và trạng thái

```{code-cell} python
:tags: [hide-input]
report.coverage()
```

30.043/32.936 observed versions có finalized tree (91,22%); 2.220 empty không phải failure. `gather_failed` là subset failed. Parsed dưới include_partial=true không đồng nghĩa mọi tree hoàn toàn sạch.

## Versions mỗi paper

```{code-cell} python
:tags: [hide-input]
report.versions()
```

Mean observed versions/paper là 1,6468. Distribution không chứa paper IDs hoặc exact version keys; không ghép với histogram khác để suy tỷ lệ thành công từng paper hoặc completeness lịch sử.

## Elements theo kind

```{code-cell} python
:tags: [hide-input]
report.elements()
```

Sentence và paragraph chiếm phần lớn unique store. Counts/paper có cả zero cho những processed paper không có kind đó; missing không bị thay bằng zero. Table/algorithm thuộc figure theo contract.

## Hierarchy và depth

```{code-cell} python
:tags: [hide-input]
report.hierarchy()
```

Depth thuộc các node occurrences của trees có edge, không phải unique rows. Có root-only documents chưa thể gán version độc lập; graph verified chỉ xác nhận structural consistency.

## Element dedup

```{code-cell} python
:tags: [hide-input]
report.dedup()
```

Giảm 3.750.765 node occurrences so với before, savings tổng 21,42%. Exact matching sau cleanup có thể chia sẻ IDs qua versions; không đồng nghĩa semantic equivalence hoặc accuracy cao hơn.

## BibTeX dedup

```{code-cell} python
:tags: [hide-input]
report.bibliography()
```

1.019.509 occurrences trở thành 897.170 exportable records. Trong snapshot này, chênh lệch số học gồm 120.875 merged duplicates và 1.464 unexportable; unresolved cũng là 1.464 nhưng không cộng thêm như một status độc lập hoặc identity cho mọi future schema.

## Field availability

```{code-cell} python
:tags: [hide-input]
report.fields()
```

Có 16 year được đánh dấu ngoài miền plausible. Title/author/DOI presence đo mức hiện diện, không tự đánh giá metadata đúng hay sai. Other_or_missing chỉ là nhóm entry type chưa nằm trong taxonomy công khai.

## Citation và conflict evidence

```{code-cell} python
:tags: [hide-input]
report.diagnostics()
```

433.939 là tổng distinct unresolved citation keys theo publication, không phải số citation occurrences hoặc tỷ lệ error. Conflicting records và conflict fields có đơn vị khác nhau. Không có denominator để tạo semantic accuracy percentage.
