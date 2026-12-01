# Phương pháp và kiến trúc

## Revision được đối chiếu

Phần này dựa trên [crawler revision 768f065](https://github.com/NewB-S2deeC0de/arXiv/tree/768f065a270df66f0272be53da6ec561fa55cab3) được ghi trong provenance (`dirty=false`): README, notebook chuẩn bị báo cáo, reporter, `ids`, `config`, `pipeline`, `scheduler`, `sources`, `progress`, `storage`, `locking`, `metrics`, `export`, `queue`, `reference_worker`, `arxiv_client` và `config/crawler.yaml`. HTTP client là `httpx`; Atom/XML được parse trong code. Không dùng OAI-PMH, Kaggle hoặc `arxiv.py` chỉ vì chúng xuất hiện trong ví dụ đề bài.

## Từ assigned ID đến snapshot theo version

`generate_ids` tạo range inclusive. Qua tháng, serial reset về 1 và phải có monthly bound thực cho tháng đầu/trung gian; hai bound được xác nhận là 24.226 cho 2024-10 và 19.951 cho 2024-11. Mỗi range bàn giao có 5.000 ID, không có nghĩa mọi tháng đều có 5.000 paper.

Discovery gọi Atom `api/query` với `id_list`, `max_results` bằng số ID yêu cầu. Suffix `vN` của latest ID được đọc để lập lịch version 1…N cho metadata, source và references. Metadata gọi ID có suffix, kiểm tra ID/version trả về; source gọi `/src/{id}v{version}`. Số version được lập lịch không phải kiểm chứng độc lập toàn bộ lịch sử revision của arXiv.

```mermaid
flowchart TD
  A[Inclusive assigned IDs và monthly bounds] --> B[Atom discovery theo ID]
  B --> C[Version jobs 1 đến N]
  C --> D[arXiv metadata và source]
  C --> E[Semantic Scholar references]
  D --> F[Staging và kiểm tra source]
  E --> G[Cache page và snapshot version]
  F --> H[Publish có checksum và progress journal]
  G --> H
  H --> I[Export schema v3]
  I --> J[Preflight và freeze 12 aggregate files]
  J --> K[Book execution offline từ JSON]
```

S2 nhận identifier `URL:https://arxiv.org/abs/{id}v{version}`. Worker hỗ trợ batch và pagination; fingerprint gắn query/fields/page size, checksum từng page, giới hạn response/snapshot và publication queue. Identifiers reference được chuẩn hóa; export dedup theo citing-paper/reference-arXiv, hợp nhất snapshot thành paper union, giữ legacy riêng. URL vN không bảo đảm S2 trả đúng bibliography lịch sử của revision đó. Missing reference snapshot không được đổi thành empty thành công.

## Pacing, concurrency và resume

Hai nhánh arXiv/S2 chạy bằng `asyncio.TaskGroup`, có lock và cooldown riêng từng service. Các worker thread tách progress, telemetry, arXiv I/O, S2 I/O và reader; publication queue có giới hạn nên không tạo vô hạn worker/network concurrency. Nhánh arXiv luân phiên discovery với metadata/source; trong mỗi service, scheduler tuần tự hóa request theo pacing trong khi publication có thể overlap nhánh khác.

Ở revision này, YAML đặt discovery/metadata batch 50, S2 batch 100, arXiv gap 3,1 giây và S2 key gap 6 giây. Config defaults có tối đa 3 attempts mỗi cycle, retry delays 10/30 giây, connect/read timeout 20/120 giây; fallback S2 429 tăng gấp đôi từ 60 giây tới trần 300 giây, vẫn tôn trọng `Retry-After` và cooldown đã lưu. Những giá trị này mô tả revision/config được đọc, không chứng minh mọi session lịch sử dùng cùng cấu hình.

Progress lưu jobs CSV, backup và journal; attempts được ghi bền trước network I/O. Journal có sequence/hash chain, replay khi resume; record cuối bị ngắt khác record hoàn chỉnh sai checksum. Resume phục hồi interrupted jobs trong scope được chọn, không tự tải lại mọi terminal result. `DatasetLock` dùng writer lock và active marker; takeover stale cần xác nhận writer cũ đã dừng. Queue điều phối range và completion marker; marker hoàn tất không chứng minh tất cả stage thành công.

`storage` ghi JSON qua temporary file, fsync và rename. Result publication có complete manifest/checksum và verification receipt. Cần phân biệt receipt lúc publish với audit đầy đủ corpus: resume tối ưu không rehash toàn bộ TeX/Bib. Export schema v3 đối chiếu normalized inputs thực sự được dùng, tạo paper/reference parquet, paper/version metrics CSV cùng manifest; không audit từng byte source của toàn bộ bốn range. Reporter đọc frozen export/receipts, kiểm tra schema, checksum, denominator rồi tạo aggregate; book chỉ cần 12 file nhỏ.

## Giữ nguyên source, loại tài nguyên ngoài TeX/Bib

Extractor nhận tar hoặc gzip, kiểm tra gzip/CRC; archive từ chối đường dẫn tuyệt đối, traversal, tên trùng, link/nonregular member và vượt giới hạn. Default mỗi member tối đa 256 MiB, tổng giải nén 1 GiB. Chỉ `.tex`/`.bib` được copy, giữ bytes nội dung; không xóa lệnh figure trong TeX. Vì loại cả file không phải hình, kích thước kept không đo riêng figure removal.

Tar không bắt buộc có TeX. PDF, DOCX được kiểm tra cấu trúc OOXML/XML/CRC và HTML qua nhận diện giới hạn có thể thành `no_tex`; HTML lỗi/captcha không được xem như source hợp lệ chỉ vì HTTP 200. Payload không nhận diện được vẫn lỗi. Không convert DOCX, `.bbl` hoặc parse bibliography ở M1.

## Case study recovery: Plain TeX

Theo ghi nhận vận hành đã sanitize trong tài liệu bàn giao, `2411.03703v1/v2` từng có 30 attempts/version với `payload_unrecognized`. HTTP 200; gzip 7.640/7.642 bytes có CRC hợp lệ, mỗi payload giải nén 30.292 bytes, header `zaslavski5.tex`. Nội dung Plain TeX dùng `\centerline`, `\noindent`, `\bye`, không có token LaTeX mà detector hiện tại tìm.

Người vận hành vá nhận diện trên SSD, test hai payload rồi resume. Ledger 29.747 jobs chỉ có hai source đổi sang succeeded, tăng source coverage thêm hai. Trước đó 20 file thiếu thuộc bốn source job được khôi phục từ bản nguồn theo checksum, không recrawl. Export cuối là `export-8be52dbbf1f2`.

Đây là local recovery được người vận hành ghi nhận, không phải bản vá đã chứng minh merge vào crawler revision trên; aggregate handoff không chứa payload/log để kiểm chứng độc lập từng chi tiết. Bài học là kiểm tra định dạng/CRC trước khi quy lỗi network; HTTP 200 không đủ để phân loại thành công. Chưa thể khẳng định giải quyết mọi Plain TeX hay audit toàn bộ raw corpus. Regression tests và bootstrap checkout độc lập thuộc follow-up ở repo crawler.
