# Standardization và deduplication

## B1: nội dung sau cleanup

`standardization.normalize`, scanner và parser adapter xử lý cleanup, whitespace, math và sentence boundaries trong khi giữ cấu trúc/provenance. Inline math được đưa về `$...$`, các dạng `$$...$$`, `\[...\]` và displaymath về `equation*` khi nhận diện được; AMS align/gather/multline giữ environment để bảo toàn alignment/numbering semantics. Formatting như placement hoặc lệnh không đóng góp semantic content được xử lý theo rules; scanner tránh split nội dung math/command thành sentence chỉ vì gặp dấu chấm. Không thể suy chất lượng cleanup của mọi macro chỉ từ counts.

## B2/B3: bibliography và citation mapping

Bibliography extraction/selection dựa trên blocks A2/A3, source map, `\bibitem` và `.bib` resources. Selected BibTeX entries được chuẩn bị thành occurrences có provenance, không parse mọi file thừa trong thư mục. Thiếu `.bib`, source mapping failure hoặc invalid keys có thể tạo partial/unexportable/unresolved evidence.

`b3_policy.unify_references` dùng DOI evidence và policy quyết định canonical keys. Metadata similarity candidates không tự trở thành semantic merge. Field union giữ các giá trị có bằng chứng tương thích; conflicting fields giữ unknown và evidence thay vì tùy ý chọn một giá trị. Canonical key collisions và ambiguous mapping được kiểm tra. Remap `\cite{}` dùng scope `(publication, version, old_key)`, không một global old-key map.

Ví dụ dưới đây hoàn toàn **synthetic, chỉ minh họa rules**, không phải raw record hay QC của dataset: version 1 có key `oldA` với title/year; version 2 có `oldB` với cùng DOI đã chuẩn hóa và thêm journal. Nếu policy xác nhận cùng reference và không có conflict, row canonical có thể union title/year/DOI/journal, rồi cite keys của từng version trỏ về key đó. Nếu DOI/field evidence mâu thuẫn hoặc mapping ambiguous, không được khẳng định merge đã giải quyết đúng reference.

| Synthetic version | Old key | Canonical key sau quyết định hợp lệ | Ý nghĩa |
|---|---|---|---|
| 1 | oldA | ref1 | Cite version 1 remap theo mapping version 1 |
| 2 | oldB | ref1 | Cite version 2 remap theo mapping version 2 |

Presence của title, author hoặc DOI trong output chỉ là availability proxy. M2 BibTeX entries khác reference snapshots M1 và khác matching ground truth E1.

## C2: shared IDs qua versions

C2 so exact content sau cleanup, có thể dùng normalized comparison mà giữ stored content. Khi content xuất hiện ở version khác, non-root element có thể dùng lại ID; lặp cùng content trong **cùng version** vẫn giữ occurrence riêng. Document roots luôn unique cho từng version.

Ví dụ synthetic sau dùng publication string `illustration` để thể hiện schema; không phải arXiv ID thật hoặc kết quả đo:

| element_id | arxiv_id | kind | content |
|---|---|---|---|
| illustration#root1 | illustration | document | Root version 1 |
| illustration#root2 | illustration | document | Root version 2 |
| illustration#h1 | illustration | heading | Intro |
| illustration#h2 | illustration | heading | Method |
| illustration#s1 | illustration | sentence | Câu chung sau cleanup. |

| arxiv_id | version | element_id | parent_id |
|---|---:|---|---|
| illustration | 1 | illustration#h1 | illustration#root1 |
| illustration | 1 | illustration#s1 | illustration#h1 |
| illustration | 2 | illustration#h2 | illustration#root2 |
| illustration | 2 | illustration#s1 | illustration#h2 |

```mermaid
flowchart LR
  R1[Root v1] --> H1[Intro v1]
  H1 --> S[Shared sentence ID]
  R2[Root v2] --> H2[Method v2]
  H2 --> S
```

Đây là hai version trees tham chiếu cùng element store; không phải một tree có hai parent trong cùng version. Before counts node occurrences qua versions, after counts unique stored rows. Với BibTeX, before-after còn chịu unexportable/unresolved policy nên không mặc nhiên bằng duplicates.

Nguồn: [C2 dedup](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/src/parser/dedup.py), [publication standardization](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/src/standardization/publication.py), [B3 policy](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/src/standardization/b3_policy.py).
