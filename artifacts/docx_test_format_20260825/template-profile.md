# Hồ sơ template

Trạng thái: UNSUPPORTED
Template: `inputs/templates/test_format_template.docx`
Danh tính template: SHA-256 `49a36b1d4418d449cd78a346d79810bcb2fe89bb3a92263b1b3d925bd046d909`
Phiên bản OfficeCLI: `1.0.144`
Cập nhật lần cuối: 2026-08-25

## Kiểm kê cấu trúc

| Hạng mục | Số lượng | Lệnh làm bằng chứng | Ghi chú |
|---|---:|---|---|
| Section vật lý | 2 | `officecli query rehearsal.docx section --json` | A4; section 1 lowerRoman/titlePage; section 2 oddPage |
| Đoạn văn | 61 outline / 100 query results gồm header/footer/note | `officecli view rehearsal.docx outline`; `officecli query ... paragraph --json` | Có nhiều nội dung tồn đọng, paraId ổn định |
| Bảng | 2 | `officecli query ... table --json` | 2 bảng, không thuộc slot component |
| Field/TOC | 17 field | `officecli query ... field --json` | Có `PAGEREF`, `PAGE`, `STYLEREF`, `SEQ` |
| Bookmark | Có bookmark trong paragraph; query cấp file trả 0 | `officecli query ... paragraph --json` | Bookmark TOC/reference hiện hữu, phải bảo toàn |
| Media/relationship | 1 picture | `officecli query ... picture --json` | Inline 14.0cm × 7.2cm, alt text, crop, relId |

## Inventory thành phần và năng lực đã kiểm

| Thành phần/biến thể | Có trong template/yêu cầu | Help theo element/operation | Diễn tập placement/ghi/readback/cleanup | Trạng thái và giới hạn |
|---|---|---|---|---|
| Paragraph/body | Có cả hai | `officecli help docx paragraph` | `set` theo `paraId`, query text/style/field | SUPPORTED trong slot đã nêu |
| Picture inline | Có và có trong nguồn | `officecli help docx picture` | `set src/alt/width/height`, query `picture`, render | QUALIFIED cho `figure_caption_01` |
| Caption paragraph + fields | Có và có trong nguồn | `officecli help docx paragraph`, `officecli query ... field` | Đổi run text, xoá text thừa ở run, field count giữ 17, validate, render | SUPPORTED WITH REVIEW; field numbering hiển thị theo template |
| Markdown image importer | Nguồn có ảnh | giới hạn importer trong `input-normalization.md` | Không dùng importer cho ảnh; dùng native picture | Không phải cơ sở kết luận native unsupported |
| Heading/body đầy đủ của Markdown | Nguồn có; template có scaffold nhưng không có slot rỗng riêng | `officecli help docx paragraph` | Chưa có rehearsal thay thế toàn body mà vẫn chứng minh bảo toàn toàn bộ bookmark/TOC/section | UNSUPPORTED cho yêu cầu đầy đủ dưới strict-slot |

## Section vật lý

| Section | Kiểu ngắt/carrier | Hình học | Tham chiếu header/footer | Diễn giải ngữ nghĩa | Bằng chứng |
|---:|---|---|---|---|---|
| 1 | carrier đầu tài liệu | 21×29.7cm; margins 2.5/2/3.5/1.5cm | header 1/2, footer 1; lowerRoman; titlePage | phần đầu | `work/template-section-query.json` |
| 2 | `oddPage` | 21×29.7cm; margins 2.49/2.01/3.5/1.5cm | header 3; titlePage | thân báo cáo | `work/template-section-query.json` |

## Thẩm quyền sửa đổi

Policy: `none`
Phê duyệt: NONE
Mode: strict-slot

| Managed zone/thao tác | Anchor | Hành động về quyền sở hữu | Diễn tập/readback | Trạng thái |
|---|---|---|---|---|
| `figure_caption_01` | start `114C20C7`, end `450E8917` | replace media và run text; preserve field/bookmark | picture/field/paragraph query, validate, screenshot | QUALIFIED |
| Body Markdown đầy đủ | không có ranh giới slot riêng an toàn | không được xoá/rebuild nội dung template dưới strict-slot | chưa có rehearsal đủ phạm vi | UNSUPPORTED |

## Các vùng bảo toàn

| ID | Vùng/anchor | Lý do bảo toàn | Phép kiểm bằng readback |
|---|---|---|---|
| preserved-sections | `/section[1]`, `/section[2]` | section carrier/hình học | query section trước/sau |
| preserved-fields | 17 field, gồm `PAGEREF`, `PAGE` | field/TOC/navigation | query field trước/sau |
| preserved-equation | `/body/oMathPara[1]` | native equation ngoài slot | query equation `E = mc^2` |
| preserved-headers | `/header[1..3]`, `/footer[1]` | header/footer | query header/footer |
| preserved-tables | `/body/tbl[1..2]` | bảng template | query table hình dạng |

## Baseline trước/sau cho bề mặt bảo toàn và managed

| Bề mặt | Chủ sở hữu/trạng thái sau policy | Inventory trước | Phép đối chiếu sau | Delta được phép |
|---|---|---|---|---|
| Section/header/footer | preserved | 2 section; header/footer refs như trên | chưa chạy output cuối | không đổi |
| Field/bookmark | preserved | 17 field; bookmark trong paragraph | rehearsal giữ 17 field | chỉ đổi run caption, không xoá field |
| Media trong slot | component-owned | 1 picture, `rId12` | rehearsal 1 picture, relId mới, alt mới | thay asset/alt/kích thước trong slot |
| Equation/table/theme/numbering | preserved | query baseline | chưa chạy output cuối | không đổi |

## Các slot ngữ nghĩa

| Slot | Section vật lý | Anchor đầu/cuối | Mode | Thành phần được phép | Hàng xóm được bảo toàn | Diễn tập |
|---|---:|---|---|---|---|---|
| `figure_caption_01` | 2 | `114C20C7` → `450E8917` | replace nội dung component, preserve field | picture inline, caption paragraph, alt text | section carrier, caption fields/bookmark, body sau | `work/rehearsal-*` |
| `source_following_body` | 2 | `4C9C80FE` | fill existing paragraph | paragraph | bookmarkEnd và style paragraph | `work/rehearsal-*` |

## Exemplar theo vai trò

| Vai trò/thành phần | Đường dẫn ổn định | Nhân bản an toàn? | Công thức có kiểu | Bằng chứng readback | Mẫu thị giác | Phạm vi sửa chữa | Lý do |
|---|---|---|---|---|---|---|---|
| Picture | `/body/p[@paraId=114C20C7]/r[1]` | Không nhân bản; set tại chỗ | 14.0cm × 7.2cm, inline, alt | `rehearsal-picture-after.json` | `rehearsal-contact-cleanup.png`, đã xem | picture node duy nhất | đúng component ảnh hiện hữu |
| Caption | `/body/p[@paraId=450E8917]` | Không nhân bản vì có field/bookmark | italic, center, 14pt, 1.2x | paragraph/field query | `rehearsal-contact-cleanup.png`, đã xem | chỉ run text trong paraId | bảo toàn `STYLEREF`/`SEQ`; field hiện ra `..` |
| Body sau ảnh | `/body/p[@paraId=4C9C80FE]` | Không nhân bản | `Normal_style`, justify, 14pt, 1.5x | paragraph query | `rehearsal-contact-cleanup.png`, đã xem | đúng paragraph | đúng vai trò đoạn sau ảnh |

## Độ trung thực vai trò và điều kiện sửa chữa

| Vai trò/thành phần | Chuẩn có kiểu dự kiến | Trạng thái chuẩn thị giác | Công thức mục tiêu có phạm vi | Trạng thái: MATCHED / REPAIRABLE / UNSUPPORTED |
|---|---|---|---|---|
| Picture | inline; 14.0×7.2cm; alt đầy đủ; crop giữ nguyên | MATCHED trong rehearsal | set picture tại `114C20C7`, query lại | MATCHED |
| Caption | center; italic; 14pt; 1.2x; field numbering giữ nguyên | REPAIRABLE: visible field result là `..`, không phải `1` | chỉ set run text; không có recipe an toàn để vừa giữ field vừa ép kết quả `1` | REPAIRABLE |
| Full source manuscript | không có body slot độc lập đã thẩm định | chưa áp dụng | không có công thức an toàn dưới strict-slot | UNSUPPORTED |

## Support matrix của thành phần

| Thành phần | Trạng thái | Slot/exemplar | Đường ghi/readback | Ranh giới cần rà soát |
|---|---|---|---|---|
| Ảnh–caption | SUPPORTED WITH REVIEW | `figure_caption_01` | native picture + paragraph run set + query + validate | field numbering hiển thị `..`; cần policy cho phép xử lý field để đạt đúng `Figure 1` |
| Alt text | SUPPORTED | picture `alt` | picture query | accessibility metadata không hiển thị |
| Full Markdown headings/prose | UNSUPPORTED | none | chưa có đường placement strict-slot | cần policy/slot body được duyệt |
| Existing fields/bookmarks | SUPPORTED for preserve | inventory toàn file | query field/paragraph | không refresh TOC |

## Các phương án raw

None.

## Bằng chứng diễn tập slot

| Slot | Độ phủ của sentinel | Kết quả cấu trúc/bảo toàn | Đã xem bản render | Kết quả |
|---|---|---|---|---|
| `figure_caption_01` | ảnh mới, alt, caption ngắn/dài, đoạn sau ảnh | validate passed; 1 picture; field count 17; caption field còn | Có, `rehearsal-contact-cleanup.png` | QUALIFIED |
| Full source manuscript | heading/body/ảnh/caption theo thứ tự nguồn | chưa có boundary an toàn cho toàn body | Không áp dụng | UNSUPPORTED |

## Phủ thị giác diễn tập

| Tổng số trang | Trang đã xem ở cỡ đọc được | Ranh giới/vai trò được phủ | Khoảng trống còn lại | Trạng thái |
|---:|---|---|---|---|
| 8 trang trong contact sheet | toàn contact sheet, component ở trang thân báo cáo | picture/caption/body sau ảnh và header/footer nhìn thấy | không xem riêng từng trang full-size | BLOCKED — VISUAL BACKEND |

## Giới hạn đã biết

Template đã có manuscript và navigation fields, nhưng không có slot được đánh dấu cho toàn bộ Markdown nguồn. Strict-slot không cấp quyền xoá/tái sinh các heading/body/TOC cũ. Vì vậy chỉ component ảnh–caption và đoạn ngay sau ảnh đạt rehearsal; yêu cầu đưa toàn bộ Markdown vào đúng thứ tự là `UNSUPPORTED` cho hồ sơ hiện tại.

## Phán quyết thẩm định

`QUALIFIED` chỉ cho placement ảnh và bảo toàn cấu trúc field trong slot `figure_caption_01`; caption có trạng thái `REPAIRABLE` do kết quả field hiển thị `..`. Hồ sơ tổng thể là `UNSUPPORTED` cho việc dựng toàn bộ `component_figure_caption.md` vì thiếu slot body/authority đã thẩm định và chưa có recipe hợp lệ để đạt caption hiển thị chính xác. Không được gọi hồ sơ này là `FORMALLY VERIFIED`.
