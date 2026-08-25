# Hồ sơ template

Trạng thái: QUALIFIED
Template: `inputs/templates/test_format_template.docx`
Danh tính template: SHA-256 `49a36b1d4418d449cd78a346d79810bcb2fe89bb3a92263b1b3d925bd046d909`
Phiên bản OfficeCLI: `1.0.144`
Cập nhật lần cuối: 2026-08-25

## Kiểm kê cấu trúc

| Hạng mục | Số lượng | Lệnh làm bằng chứng | Ghi chú |
|---|---:|---|---|
| Section vật lý | 2 | `officecli query ... section --json` | A4; section 2 `oddPage`; header/footer refs giữ nguyên. |
| Đoạn văn | 61 theo stats; 100 query results | `officecli view ... stats --json`, `query ... paragraph --json` | Có paraId ổn định cho vùng thân cũ. |
| Bảng | 2 | `officecli query ... table --json` | Bảng 1: 11x2; bảng 2: 4x3. |
| Field/TOC | 17 field | `officecli query ... field --json` | PAGEREF đã evaluated; bảo toàn. |
| Bookmark | 0 query bookmark độc lập | `officecli query ... bookmark --json` | Bookmark nằm trong các node heading/field nhưng không được policy sửa. |
| Media/relationship | 1 picture, `relId=rId12` | `officecli query ... picture --json` | Bảo toàn ngoài managed zone. |

## Inventory thành phần và năng lực đã kiểm

| Thành phần/biến thể | Có trong template/yêu cầu | Help theo element/operation | Diễn tập placement/ghi/readback/cleanup | Trạng thái và giới hạn |
|---|---|---|---|---|
| Markdown heading/paragraph/table | Có cả hai | `officecli help docx markdown`, `paragraph`, `table` | Rehearsal replace zone + add sentinel; validate/readback | SUPPORTED trong managed zone; style cần readback sau import. |
| Display equation | Có trong template; 10 block trong nguồn | `officecli help docx equation`, `help move` | Add native display equation, move `--before` sentinel, query, validate | SUPPORTED WITH REVIEW; formula placement đã diễn tập, formula readback dùng text query. |
| Inline math | Có 25 span trong nguồn | `officecli help docx equation` | Chưa có recipe split/ghép run giữa text; không được importer làm phẳng | UNSUPPORTED; phải giữ lại verdict, không bàn giao như đã chuyển đổi. |
| Bảng chữ nhật | Có 7 bảng nguồn | `help docx table` | Template table readback và Markdown table import cần kiểm ở output | SUPPORTED WITH REVIEW; kiểm rows/cols/cell/render. |
| Picture template | Có 1 | `help docx paragraph`, `picture` | Query trước/sau; không thay đổi | SUPPORTED preserve ngoài zone. |
| Field/TOC | Có 17 | `help docx field` | Query trước/sau | SUPPORTED preserve; cache không được gọi là cập nhật theo outline mới. |

## Section vật lý

| Section | Kiểu ngắt/carrier | Hình học | Tham chiếu header/footer | Diễn giải ngữ nghĩa | Bằng chứng |
|---:|---|---|---|---|---|
| 1 | carrier cuối section | 21x29.7cm; lề 2.5/2/3.5/1.5cm; `lowerRoman`; title page | default `/header[2]`, first `/header[1]`, footer `/footer[1]` | cover/front matter | `template-sections.json`, screenshot template-contact.png |
| 2 | `oddPage` | 21x29.7cm; lề 2.49/2.01/3.5/1.5cm | default `/header[3]` | main manuscript | `template-sections.json`, rehearsal-sections-after.json |

## Thẩm quyền sửa đổi

Policy: `artifacts/test_format_template_build_20260825/template-policy.md`
Phê duyệt: APPROVED
Mode: managed-manuscript

| Managed zone/thao tác | Anchor | Hành động về quyền sở hữu | Diễn tập/readback | Trạng thái |
|---|---|---|---|---|
| `main_manuscript`, replace | start `04C2E2D0`, end `3F0FE4AF` | Thay toàn bộ text/body cũ trong zone bằng nguồn | `rehearsal-replace-batch.json`; 20/20 operations succeeded; validate passed | QUALIFIED |
| Preserve infrastructure | section/header/footer/field/picture/table[1] | Chỉ đọc | rehearsal inventory trước/sau giữ 2 section, 17 field, 1 picture, 1 table | QUALIFIED |

## Các vùng bảo toàn

| ID | Vùng/anchor | Lý do bảo toàn | Phép kiểm bằng readback |
|---|---|---|---|
| `section_geometry` | `/section[1]`, `/section[2]` | Hạ tầng bố cục | JSON section trước/sau. |
| `headers_footers` | `/header[1..3]`, `/footer[1]` | Running content/page surface | Query header/footer trước/sau. |
| `front_matter` | Trước `04C2E2D0` | Bìa, TOC, danh mục template | Text/field/picture/table inventory. |
| `template_media` | `/body/p[@paraId=114C20C7]/r[1]` | Không có asset nguồn tương ứng | Query picture `relId`, kích thước, alt. |

## Baseline trước/sau cho bề mặt bảo toàn và managed

| Bề mặt | Chủ sở hữu/trạng thái sau policy | Inventory trước | Phép đối chiếu sau | Delta được phép |
|---|---|---|---|---|
| Section | preserve | 2 section, hình học như trên | query section output | none |
| Field | preserve | 17 evaluated PAGEREF | query field output | none; cache có thể stale theo nội dung mới |
| Media | preserve ngoài zone | 1 picture, `rId12` | query picture output | none |
| Main manuscript | managed/replace | text cũ, table[2], equation, picture/caption trong zone | heading/text/table/equation query | replace đúng zone |

## Các slot ngữ nghĩa

| Slot | Section vật lý | Anchor đầu/cuối | Mode | Thành phần được phép | Hàng xóm được bảo toàn | Diễn tập |
|---|---:|---|---|---|---|---|
| `main_manuscript` | 2 | `04C2E2D0` → `3F0FE4AF` | replace | heading, paragraph, table, display equation | front matter trước start; section carrier/header/footer | QUALIFIED rehearsal |

## Exemplar theo vai trò

| Vai trò/thành phần | Đường dẫn ổn định | Nhân bản an toàn? | Công thức có kiểu | Bằng chứng readback | Mẫu thị giác | Phạm vi sửa chữa | Lý do |
|---|---|---|---|---|---|---|---|
| H1 | `/body/p[@paraId=051169A1]` | Không nhân bản bookmark; gõ/nhập có style | `Heading1`, 14pt, Times New Roman, bold, center, 1.5x | `exemplar-h1.json` | template-contact.png | H1 mới trong zone | Exemplar đúng vai trò chương. |
| H2 | `/body/p[@paraId=05E2D782]` | Không nhân bản bookmark | `Heading2`, 14pt, bold, justify, 1.5x | `exemplar-h2.json` | template-contact.png | H2 mới trong zone | Exemplar đúng vai trò mục. |
| Body | `/body/p[@paraId=3B91656F]` | Không nhân bản bookmark | Normal, 14pt, justify, firstLineIndent 28.35pt, 1.5x | `exemplar-body.json` | template-contact.png | paragraph mới trong zone | Exemplar body có kiểu đầy đủ. |
| Table header/cell | `/body/tbl[2]/tr[1]/tc[1]` | Không nhân bản | 12pt, bold, center, Times New Roman | `exemplar-table-cell.json` | template-contact.png | table mới trong zone | Exemplar cell đã readback. |
| Display equation | `/body/oMathPara[1]` | Không nhân bản | `mode=display`, FormulaParser | `template-equations.json`; rehearsal equation add/move | screenshot rehearsal | equation node mới | Native equation đã thử move trước anchor. |

## Độ trung thực vai trò và điều kiện sửa chữa

| Vai trò/thành phần | Chuẩn có kiểu dự kiến | Trạng thái chuẩn thị giác | Công thức mục tiêu có phạm vi | Trạng thái: MATCHED / REPAIRABLE / UNSUPPORTED |
|---|---|---|---|---|
| H1/H2/body | Exemplar JSON tương ứng | REPAIRABLE nếu importer không thừa kế đúng kiểu | `set` chỉ trên paraId mới trong zone | REPAIRABLE |
| Bảng | Hình dạng và cell format theo exemplar | REPAIRABLE sau render | kiểm rows/cols/cell; set cục bộ | REPAIRABLE |
| Display equation | native display, đúng vị trí | REPAIRABLE nếu parser/render lệch | add + move trước marker | REPAIRABLE |
| Inline math | không có exemplar placement | chưa có chuẩn chấp nhận | không có recipe an toàn | UNSUPPORTED |

## Support matrix của thành phần

| Thành phần | Trạng thái | Slot/exemplar | Đường ghi/readback | Ranh giới cần rà soát |
|---|---|---|---|---|
| Heading/paragraph | SUPPORTED WITH REVIEW | `main_manuscript`, H1/H2/body | Markdown add, query paragraph, set có kiểu | toàn bộ nguồn dài |
| GFM table | SUPPORTED WITH REVIEW | table exemplar | Markdown add, query table/cell | 7 bảng |
| Display equation | SUPPORTED WITH REVIEW | equation exemplar | add native, query text/mode, move, validate | 10 marker |
| Inline equation | UNSUPPORTED | none | chưa có placement recipe | 25 span |
| Existing fields/media/sections | SUPPORTED | preserve anchors | query trước/sau | front matter/infrastructure |

## Các phương án raw

None.

## Bằng chứng diễn tập slot

| Slot | Độ phủ của sentinel | Kết quả cấu trúc/bảo toàn | Đã xem bản render | Kết quả |
|---|---|---|---|---|
| `main_manuscript` | text sentinel, remove/replace; equation add/move sentinel | 20/20 operations succeeded; validate passed; 2 section/17 field/1 picture/1 table preserved | template-contact.png và rehearsal-contact.png đã xem | QUALIFIED cho thao tác policy |

## Phủ thị giác diễn tập

| Tổng số trang | Trang đã xem ở cỡ đọc được | Ranh giới/vai trò được phủ | Khoảng trống còn lại | Trạng thái |
|---:|---|---|---|---|
| 5 trong rehearsal contact sheet | Trang 1–5 ở kích thước đọc được qua ảnh render | cover, TOC, danh mục, media, vùng thay thế | Chưa có source dài trong rehearsal | MATCHED cho hạ tầng; output dài cần QA riêng |

## Giới hạn đã biết

- TOC/PAGEREF cũ được bảo toàn theo policy và có thể không khớp outline mới; không gọi chúng là TOC hiện hành.
- Inline math chưa có recipe đặt giữa run nên là `UNSUPPORTED`; không được làm phẳng thành body như thể đã chuyển đổi.
- Content nguồn dài, nên cần xem các trang đầu/giữa/cuối và mọi trang chứa bảng/equation.

## Phán quyết thẩm định

`QUALIFIED` cho `main_manuscript` replace, bảo toàn section/header/footer/field/media ngoài zone, Markdown heading/paragraph/table, và native display equation add/move theo sentinel trên OfficeCLI `1.0.144`. Inline math là `UNSUPPORTED` với ranh giới chính xác nêu trên; hồ sơ này không cấp phép bàn giao một output tuyên bố đã chuyển đổi inline math.
