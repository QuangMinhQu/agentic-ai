# Báo cáo QA

Đầu ra: `output/component_figure_caption.docx`
Cập nhật lần cuối: 2026-08-25

| Gate | Trạng thái | Lệnh làm bằng chứng/lượt rà soát | Kết quả và các lần sửa |
|---:|---|---|---|
| 0 Phạm vi và toàn vẹn nội dung | FAIL | `inputs/content-plan.md`, output paragraph query | Component ảnh/caption và đoạn sau ảnh có; toàn bộ heading/prose nguồn chưa có mapping an toàn |
| 1 Năng lực và điều kiện tiên quyết | FAIL | `template-profile.md`, help/rehearsal logs | Native picture đạt; full body slot và caption exact numbering chưa đạt |
| 2 Toàn vẹn thực thi | PASS | `run-log.md`, output copy | Output là bản copy của rehearsal; input không đổi |
| 3 Schema và issue | PASS có cảnh báo template | `output/validate.json`, `output/issues.json` | Validate passed; issues chủ yếu duplicate styles/empty paragraphs tồn tại sẵn, không sửa vì preserved |
| 4 Tuân thủ policy về cấu trúc | PASS trong phạm vi preserve đã kiểm | `output/section-query.json`, `field-query.json`, picture query | Chưa chứng minh toàn bộ inventory trước/sau vét cạn |
| 5 Cấu trúc ngữ nghĩa | FAIL | output paragraph query + content plan | Ảnh đứng trước caption và đoạn sau ảnh đúng; full Markdown heading order chưa được đưa vào |
| 6 Readback định dạng | FAIL | output paragraph/picture query | Picture đạt; caption field hiển thị `..`, không đạt `Figure 1.` |
| 7 Soi bằng mắt | BLOCKED — VISUAL BACKEND | screenshot output đã tạo và đã xem contact sheet | Có thể xem contact sheet trong môi trường này; chưa có full-page coverage đủ để PASS theo V3 |
| 8 Tuyên bố bàn giao | UNSUPPORTED | tổng hợp Gate 0–7 | Không đủ điều kiện `QA VERIFIED` |

## Tuyên bố bàn giao

`UNSUPPORTED`

## Giới hạn và các phép biến đổi

Không dùng script/Python/LibreOffice/OOXML/ZIP. Không bỏ source marker để lách component. Output chỉ là artifact staging có component ảnh–caption được xử lý trong strict slot; không tuyên bố đã dựng đầy đủ Markdown.

## Mức tuân thủ policy

| Hành động managed | Trạng thái sau bắt buộc | Trạng thái sau quan sát được | Trạng thái |
|---|---|---|---|
| Không có managed zone | none | none | PASS |
| Picture slot | replace-from-input | 1 picture, alt mới, relId mới | PASS |
| Field/bookmark/TOC/section | preserve | field count 17; section inventory giữ trong query | PASS trong rehearsal |

## Đối chiếu inventory trước/sau

| Bề mặt | Định danh/baseline trước | Kết quả sau | Delta policy cho phép | Trạng thái |
|---|---|---|---|---|
| Picture | 1, 14.0×7.2cm, old relId | 1, 14.0×7.2cm, new relId, alt source | replace asset trong slot | PASS |
| Fields | 17 | 17 | preserve | PASS |
| Sections | 2, A4, header refs | output query lưu riêng | preserve | PASS trong phạm vi query |

## Độ phủ nội dung và thị giác

| Hạng mục | Bằng chứng |
|---|---|
| Heading/khối nguồn | content plan ghi mapping; full mapping chưa đạt |
| Sentinel, placeholder và text tồn đọng | Không còn marker Markdown của ảnh; nội dung template ngoài slot còn theo preserve |
| Tổng số trang và trang đã xem ở cỡ đọc được | contact sheet 8 trang đã tạo/xem; chưa đủ full-size coverage |
| Ranh giới/role thành phần được phủ | picture, caption, body sau ảnh trên contact sheet |
| Khoảng trống chưa được xem | Các trang chưa mở riêng ở cỡ đầy đủ |

## Đối chiếu manifest component

| Source ID/component | Native/composite output | Placement/readback | Cleanup marker/syntax | Trang đã xem | Trạng thái |
|---|---|---|---|---|---|
| `figure_caption_01` | picture + caption paragraph + fields | 1 picture; alt; 14.0×7.2cm; field còn | không còn Markdown image marker | contact sheet trang thân báo cáo | UNSUPPORTED exact caption numbering |
| source-following paragraph | paragraph | text readback đúng | không có marker | contact sheet trang thân báo cáo | SUPPORTED WITH REVIEW |

## Delta độ trung thực và vòng lặp sửa chữa

Sổ ghi: `fidelity-delta.md`

| Vai trò/vấn đề | Delta ban đầu | Các vòng sửa chữa | Trạng thái có kiểu/thị giác cuối cùng | Kết quả |
|---|---|---:|---|---|
| Picture | none | 0 | MATCHED theo readback; visual coverage hạn chế | PASS |
| Caption | field result `..` | 1 cleanup run | REPAIRABLE nhưng không có quyền sửa field | UNSUPPORTED |
| Full body | không có slot | 0 | UNSUPPORTED | REJECTED |

## Dữ kiện của đầu ra

- Số trang/section: 8 trang theo screenshot contact; 2 section theo baseline.
- Trạng thái xem bằng mắt: `BLOCKED — VISUAL BACKEND` theo coverage V3; screenshot đã tạo và đã xem contact sheet.
- Template gốc không đổi: có.
- Nội dung gốc không đổi: có.
