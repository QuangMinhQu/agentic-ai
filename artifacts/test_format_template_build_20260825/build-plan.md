# Kế hoạch dựng

Trạng thái: EXECUTED
Cập nhật lần cuối: 2026-08-25

## Đầu vào và đầu ra

- Template: `inputs/templates/test_format_template.docx`
- Hồ sơ template: `artifacts/test_format_template_build_20260825/template-profile.md`
- Policy template/phê duyệt: `artifacts/test_format_template_build_20260825/template-policy.md`, APPROVED
- Mode thẩm quyền: `managed-manuscript`
- Kế hoạch nội dung: `artifacts/test_format_template_build_20260825/content-plan.md`
- Bản copy đầu ra: `artifacts/test_format_template_build_20260825/output/test_noidung.docx`

## Điều kiện tiên quyết

- Hash template và OfficeCLI đã ghi; bản gốc không sửa.
- Rehearsal replace đạt 20/20 operations, validate passed, screenshot đã xem.
- Anchor đầu `04C2E2D0` và anchor cuối `3F0FE4AF` đã được query trên template; positional paths chỉ dùng trong batch rehearsal trước khi các anchor ổn định được chạm tới.
- Đã tra help cho `markdown`, `paragraph`, `table`, `equation`, `field`, `bookmark`, `move`, và `view screenshot`.
- Inline math là ranh giới `UNSUPPORTED`; không được xóa marker hay tuyên bố QA VERIFIED nếu chưa có quyết định khác.
- Rehearsal native EQ-007 đã cảnh báo `unrecognized_latex_command: \big`; retry chỉ được dùng công thức parser-safe đã ghi rõ trong content-plan/fidelity-delta, thay `\big(...)` bằng `(...)` để không đổi nghĩa toán học.

## Các bất biến được bảo toàn

- Hai section, hình học, carrier, header/footer, theme/style/numbering, 17 field và 1 picture ngoài managed zone.
- Template gốc và Markdown gốc.
- Không dùng raw, Python, python-docx, LibreOffice, Pandoc để ghi DOCX, hoặc script dự án.

## Inventory trước/sau bắt buộc

| Bề mặt policy sở hữu | Định danh/baseline trước | Trạng thái sau dự kiến | Query/so sánh độc lập |
|---|---|---|---|
| Section | 2 section, JSON `template-sections.json` | giống hệt | `query output section --json` |
| Header/footer | `/header[1..3]`, `/footer[1]` | giống hệt | query header/footer |
| Field | 17 evaluated PAGEREF | preserve | query field |
| Media | 1 picture `rId12` ngoài zone | preserve | query picture |
| Main body | text cũ, table[2], picture/equation trong zone | source headings/paragraphs/tables + 10 native display equations | query paragraph/table/equation + text diff |

## Transaction component

| Pha/adapter | Copy staging hoặc batch | Component/marker bị ảnh hưởng | Điều kiện commit/promote | Rollback/copy sạch |
|---|---|---|---|---|
| Copy | `cp template.docx output/test_noidung.docx` | none | hash output initially matches template | xóa output, copy lại |
| Replace | `replace-zone-batch.json` | managed body cũ | atomic success, query anchors, validate | bỏ output và copy lại |
| Markdown import | `work/content-staging.md` | source groups + EQ markers | marker count 10, headings/tables present | bỏ output và copy lại |
| Native equations | add 10 equation + move before each marker | EQ-001..010 | formula text/order/mode query + validate | bỏ output và copy lại |
| Cleanup | remove only EQ markers after native checks | staging markers | no marker remains; validate | rollback output nếu marker cleanup không đạt |

## Quyền sở hữu managed và trạng thái dự kiến sau khi dựng

| Zone/cấu trúc | Hành động của policy | Kiểm kê trước | Trạng thái dự kiến sau khi dựng | Điểm kiểm tra bằng chứng |
|---|---|---|---|---|
| `main_manuscript` | replace | template body from `04C2E2D0` through `3F0FE4AF` | source-only body, except native equations replacing sentinels | view text, outline, query paragraph/table/equation |
| template picture/caption in zone | remove with managed zone | 1 picture at `114C20C7` | no template picture in body; preserve media outside zone | query picture |
| front matter fields | preserve | 17 field | 17 field | query field |

## Thẩm quyền sửa chữa độ trung thực

- Policy cho phép sửa định dạng vai trò có phạm vi: có
- Số vòng lặp sửa chữa khác biệt tối đa cho mỗi vai trò/lớp vấn đề: 3
- Môi trường xem bằng mắt và đường bàn giao: OfficeCLI screenshot HTML backend; phải xem các trang đại diện ở kích thước đọc được.

| Vai trò/lớp vấn đề | Exemplar template | Phạm vi mục tiêu đầu ra được phép | Kết quả có kiểu/thị giác dự kiến |
|---|---|---|---|
| H1/H2/H3/body | exemplar JSON | paragraph mới trong `main_manuscript` | giữ Times New Roman, cỡ 14pt, heading hierarchy, body justify/indent/1.5x |
| Tables | `/body/tbl[2]` cell exemplar | table/cell mới trong zone | hình chữ nhật, cell text không mất |
| Display equations | `/body/oMathPara[1]` | 10 node native đã move theo marker | đúng thứ tự và mode display |

## Anchor

| Slot | Anchor | Phép kiểm phân giải | Có hiệu lực tới |
|---|---|---|---|
| `main_manuscript` start | `/body/p[@paraId=04C2E2D0]` | unique query result 1 trên template | trước replace |
| `main_manuscript` end | `/body/p[@paraId=3F0FE4AF]` | unique query result 1 trên template | trước replace |
| EQ markers | unique source sentinel | query paragraph text and paraId after import | add/move/cleanup từng marker |

## Các pha sửa đổi theo thứ tự

| Pha | Ý định | Selector ổn định | Truy vấn lại sau đó? | Readback dự kiến |
|---:|---|---|---|---|
| 0 | copy output | file path | hash | copy template |
| 1 | replace body | stable paraId + reverse positional tail batch rehearsed | yes | no old body/table[2]/equation/picture |
| 2 | import staging | `/body` add with `src` | yes | 11 headings, 7 tables, 10 EQ markers |
| 3 | native equations | add equation then current `/body/oMathPara[i]`; move before queried marker | yes after every logical batch | 10 display equations in source order |
| 4 | typed repair if needed | only queried new paraIds in zone | yes | exemplar properties |
| 5 | cleanup and save | marker paraIds after native checks | yes | no staging markers; validate |
| 6 | QA | output path | yes | validate/issues/readback/screenshots |

## Các batch OfficeCLI

Batch replace được rehearsal trong `work/rehearsal-replace-batch.json`; dùng bản sao `replace-zone-batch.json` trên output. Không dùng positional paths sau khi cấu trúc thay đổi; query lại anchor/marker trước mỗi move.

Native equation recipe cho EQ-N:

```bash
officecli add output/test_noidung.docx /body --type equation --prop mode=display --prop formula='PAYLOAD'
officecli query output/test_noidung.docx equation --json
officecli move output/test_noidung.docx /body/oMathPara[N] --before '/body/p[@paraId=MARKER_PARAID]'
officecli query output/test_noidung.docx equation --json
```

Cleanup chỉ chạy sau query/validate/render của equation đạt:

```bash
officecli remove output/test_noidung.docx '/body/p[@paraId=MARKER_PARAID]'
```

## Quy tắc rollback/thử lại

Nếu một command lỗi, warning làm thay đổi payload, marker mất, parser lỗi hoặc validate fail: dừng pha, giữ log, bỏ output và copy lại từ template gốc. Không dùng `|| true`.

## Các vòng lặp sửa chữa

Mọi delta H1/H2/body/table/equation được ghi trong `fidelity-delta.md`. Nếu readback khác exemplar, trạng thái `REPAIRING`; chỉ set cục bộ trên paraId mới trong zone, tối đa 3 vòng, rồi query/validate/screenshot lại. Không sửa global style.

## Kết quả thực thi

Đã thực thi trên bản copy output. Replace/import/native equation/move/cleanup đều đạt; đã sửa cục bộ first-line indent cho các body paragraph mới bằng batch 76 mục tiêu, validate/readback/screenshot chạy lại. Bàn giao bị giới hạn bởi 25 inline math spans là `UNSUPPORTED` và TOC/PAGEREF template được preserve theo policy nhưng không refresh theo outline mới.
