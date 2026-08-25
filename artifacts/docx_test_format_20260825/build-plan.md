# Kế hoạch dựng

Trạng thái: EXECUTED
Cập nhật lần cuối: 2026-08-25

## Đầu vào và đầu ra

- Template: `inputs/templates/test_format_template.docx`
- Hồ sơ template: `template-profile.md`
- Policy template/phê duyệt: none; strict-slot mặc định
- Mode thẩm quyền: strict-slot
- Kế hoạch nội dung: `inputs/content-plan.md`
- Bản copy đầu ra: `output/component_figure_caption.docx`

## Điều kiện tiên quyết

- SHA-256 template `49a36b1d4418d449cd78a346d79810bcb2fe89bb3a92263b1b3d925bd046d909`.
- OfficeCLI `1.0.144`.
- Chỉ dùng các anchor `paraId` đã query; truy vấn lại sau mỗi batch cấu trúc.
- Không dùng Pandoc để ghi DOCX, không dùng Python/LibreOffice/OOXML/ZIP.
- Native component rehearsal phải đạt placement, readback, cleanup và validate trước khi promote.

## Các bất biến được bảo toàn

Section geometry/carrier, header/footer, field/TOC, bookmark, numbering, theme, media ngoài slot, equation và nội dung template ngoài các node được ánh xạ.

## Inventory trước/sau bắt buộc

| Bề mặt policy sở hữu | Định danh/baseline trước | Trạng thái sau dự kiến | Query/so sánh độc lập |
|---|---|---|---|
| Section/header/footer | `template-section-query.json`, header/footer query | không đổi | query section/header/footer |
| Field/bookmark/numbering | 17 field, 0 bookmark query match cấp file nhưng paragraph có bookmark; numbering hiện hữu | field/bookmark/numbering được giữ | query field/bookmark/paragraph |
| Media | 1 picture, `relId=rId12` trong template | 1 picture trong slot, alt/source mới; media ngoài slot không đổi | query picture |
| Equation | 1 `oMathPara`, `E = mc^2` | không đổi | query equation |

## Transaction component

| Pha/adapter | Copy staging hoặc batch | Component/marker bị ảnh hưởng | Điều kiện commit/promote | Rollback/copy sạch |
|---|---|---|---|---|
| Rehearsal ảnh–caption | `work/rehearsal.docx` | `114C20C7` picture, `450E8917` caption | validate, query picture/caption/field, screenshot | copy lại template |
| Build ảnh–caption | `output/component_figure_caption.docx` | cùng slot | mọi gate 0–6 đạt; screenshot để xem | bỏ output, copy lại template |

## Quyền sở hữu managed và trạng thái dự kiến sau khi dựng

Không có managed zone. Strict slots chỉ cho phép thay nội dung trong các paraId đã nêu ở `content-plan.md`; không xoá node field/bookmark.

## Thẩm quyền sửa chữa độ trung thực

- Policy cho phép sửa định dạng vai trò có phạm vi: có, chỉ trên các paraId slot đã nêu.
- Số vòng lặp sửa chữa khác biệt tối đa cho mỗi vai trò/lớp vấn đề: 3
- Môi trường xem bằng mắt và đường bàn giao: `officecli view … screenshot --grid auto --out … --json`; phải thật sự xem ảnh.

| Vai trò/lớp vấn đề | Exemplar template | Phạm vi mục tiêu đầu ra được phép | Kết quả có kiểu/thị giác dự kiến |
|---|---|---|---|
| Caption | `450E8917`, style `Bngbiu-title`, italic, center, 14pt, 1.2x | `450E8917` runs | MATCHED hoặc REPAIRABLE |
| Picture | `114C20C7`, inline, 14.0cm × 7.2cm | `114C20C7/r[1]` | MATCHED hoặc REPAIRABLE |
| Body | `4C9C80FE`, `Normal_style`, justify, 14pt, 1.5x | `4C9C80FE` | MATCHED hoặc REPAIRABLE |

## Anchor

| Slot | Anchor | Phép kiểm phân giải | Có hiệu lực tới |
|---|---|---|---|
| figure_caption_01 | start `paraId=114C20C7`, end `paraId=450E8917` | query paragraph + picture, mỗi ID đúng một kết quả | hết batch component |
| source_following_body | `paraId=4C9C80FE` | query paragraph đúng một kết quả | hết batch text |

## Các pha sửa đổi theo thứ tự

| Pha | Ý định | Selector ổn định | Truy vấn lại sau đó? | Readback dự kiến |
|---:|---|---|---|---|
| 1 | Copy output từ template | file copy | Có | hash output khác template, input không đổi |
| 2 | Ghi text/figure native | paraId và picture path | Có | text, style, picture, alt, relId, field |
| 3 | Validate và render | output file | Có | validate PASS, screenshot lưu |

## Các batch OfficeCLI

Fallback CLI, chạy từng lệnh và dừng nếu lỗi:

```bash
officecli set output/component_figure_caption.docx /body/p[@paraId=114C20C7]/r[1] --prop src=inputs/computer-vision-workflow.png --prop alt="A computer-vision workflow with a camera, a landscape image sample, and a neural-network model." --prop width=14cm --prop height=7.2cm
officecli set output/component_figure_caption.docx /body/p[@paraId=450E8917]/r[1] --prop text="Figure "
officecli set output/component_figure_caption.docx /body/p[@paraId=450E8917]/r[4] --prop text="A source-owned computer-vision workflow used to test image placement, size, alt text, and visible caption generation."
officecli set output/component_figure_caption.docx /body/p[@paraId=4C9C80FE] --prop text="The document builder must preserve the image–caption order. The caption is part of the visible document, while the image alternative text remains accessibility metadata."
```

Các heading/prose khác được xử lý trong cùng phạm vi strict-slot theo `content-plan.md` nếu rehearsal chứng minh setter không làm mất bookmark/field; nếu không, dừng với `UNSUPPORTED` thay vì làm phẳng.

## Quy tắc rollback/thử lại

Nếu bất kỳ setter nào xoá field/bookmark, tạo warning, hoặc làm sai placement, huỷ bản copy và cập nhật `fidelity-delta.md`; không tiếp tục trên file một phần.

## Các vòng lặp sửa chữa

Chỉ mở `REPAIRING` nếu readback hoặc render cho thấy delta nằm trong các paraId được phép; ghi từng vòng vào `fidelity-delta.md`, rồi chạy lại validate/query/screenshot.

## Kết quả thực thi

Đã tạo output staging từ bản copy rehearsal. Validate đạt và native picture/alt text/readback đạt. Caption giữ được `STYLEREF`/`SEQ` nhưng render/readback hiển thị `Figure ..`, không đạt caption nguồn `Figure 1.`; toàn bộ Markdown cũng không có body slot strict-slot an toàn. Kết quả bàn giao: `UNSUPPORTED` với ranh giới nêu trong `qa-report.md`.
