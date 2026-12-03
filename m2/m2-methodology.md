# Phương pháp parsing và hierarchy

## Code và input được đối chiếu

Mô tả kỹ thuật dựa trên [parser baseline c1a6ca0](https://github.com/NewB-S2deeC0de/arXiv/tree/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540): `contract`, `adapter`, `gather`, `hierarchy`, `leaves`, `dedup`, `integration`, `pipeline`, `validation`, các module standardization và notebook `parse_colab`. Revision aggregator [1f1ee64](https://github.com/NewB-S2deeC0de/arXiv/tree/1f1ee64f3b7f349075b0221e109791749f60971e) tạo handoff, không phải bằng chứng mọi parser session lịch sử chạy đúng revision đó.

C1 adapter đọc publication/version directories của M1, kiểm marker và checksum inventory theo source record. `no_tex` thành version empty; missing/corrupt source được ghi riêng. Report chỉ đọc aggregate đã xác minh, không truy cập các directories đó hoặc kiểm chứng lại raw source bytes.

## A1: compilation path tĩnh

`gather` tìm root chứa `\documentclass`, theo các `\input`/`\include` tĩnh theo thứ tự và truyền segments có file spans. Comments không được coi là include đang hoạt động; file không reachable không tự đi vào document body. Paths không an toàn, include cycles, root mơ hồ, thiếu file và decode issues thành diagnostics. Đây là scanner tĩnh, không phải chạy TeX engine hay mở rộng mọi custom macro/conditional.

## A2/A3: cây và leaf granularity

A2 xây document root, heading, paragraph, list/item theo cấu trúc lệnh/environment, giữ raw text và provenance để B1 xử lý. Bibliography blocks được tách khỏi body hierarchy; Acknowledgements/Appendices và heading dạng starred được giữ theo rules của scanner. A3 refine body thành sentence, block formula và figure leaves, tránh split đơn giản theo mọi dấu chấm trong math, abbreviation, URL hoặc decimal.

`figure` trong C1 bao gồm table và algorithm. Handoff không có annotation riêng để đếm table/algorithm; báo cáo chỉ dùng taxonomy tám kinds đã xuất. Diagnostics và structural validation không thay thế kiểm tra semantic accuracy trên mẫu đã review.

```mermaid
flowchart TD
  A[M1 source record và marker] --> B[A1: root và static include path]
  B --> C[A2: hierarchy và bibliography blocks]
  C --> D[A3: sentence, formula, figure leaves]
  D --> E[B1/B2/B3: standardize publication]
  E --> F[C2: shared element store, edges theo version]
  F --> G[C3: publication shards và checkpoint]
  G --> H[Merge ba Parquet, coverage, manifest]
  H --> I[Read-only preflight và frozen handoff]
  I --> J[Compile book từ 12 aggregate files]
```

## C3: publication-level processing và tính tái tạo

Pipeline gather/parse các usable versions rồi gọi standardization **một lần mỗi publication**. Những finalized trees đủ điều kiện được đưa vào C2 store; counters vẫn giữ empty/partial/pending/failed/missing. Trong code baseline, tree đã finalized làm tăng `versions_parsed`; `include_partial=true` cho phép một số phiên bản partial xuất tree. Những partial chưa finalized được đếm riêng, không cộng vào parsed lần nữa.

Các publication shards, checkpoint và fingerprint cho phép resume. Input fingerprint từng publication dùng source/config evidence; policy fingerprint gắn parser/schema/include_partial/services. Fingerprint tổng `fingerprints.input` của manifest chỉ hash sorted paper IDs, không bind mọi source byte. Shards được merge vào final Parquet; manifest ghi hashes/bytes/rows và validation scope.

Core report preflight đã kiểm exact C1 schema/nullability, decode pages, IDs/joins, counts và graph consistency với SQLite/batches. Nó không chứng minh mọi historical version key đã được thu thập hoặc mọi compilation path đã parse đúng. Root-only documents không có edge để gán version độc lập trong handoff.

Ba bảng có contract: elements `(element_id, arxiv_id, kind, content)`; hierarchy `(arxiv_id, version, element_id, parent_id)`; bibtex `(arxiv_id, citation_key, entry_type, title, authors:list<string>, year:int64 nullable, doi, journal, url)`. Root document là một element, không phải child edge. Xem [docs/parsing.md đúng baseline](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/docs/parsing.md) và [contract](https://github.com/NewB-S2deeC0de/arXiv/blob/c1a6ca04b51e5e40eb74d9e9437dbc300a1e6540/src/parser/contract.py).

## Môi trường và entrypoint parser (chỉ tham khảo)

C3 dùng Python standard library và PyArrow để đọc/ghi tables; adapter dùng helper digest của repo. `src/requirements.txt` là manifest chung của crawler/parsing/matching, nên không coi mọi package trong đó đều là công cụ parsing đã dùng. Notebook `parse_colab` gọi pipeline theo publication trên CPU Colab; các historical manifest khai báo Python 3.13.18 và PyArrow 23.0.1, không cung cấp cấu hình hardware đầy đủ.

Ví dụ entrypoint được ghi trong `docs/parsing.md` tại baseline dưới đây chỉ mô tả cách chạy code upstream; **không thực thi trong task hoặc khi build report**:

```bash
PYTHONPATH=src python -m parser.cli --persistent-root runtime --limit 10
```

`--limit` giới hạn publication, `--include-partial` điều khiển policy export, resume dùng checkpoint/shards. Hướng dẫn môi trường và vận hành đầy đủ thuộc README/docs upstream; report không cài hay gọi pipeline này.
