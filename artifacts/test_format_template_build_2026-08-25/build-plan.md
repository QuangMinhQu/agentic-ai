# Kế hoạch dựng

Trạng thái: EXECUTED
Cập nhật lần cuối: 2026-08-25

## Đầu vào và đầu ra

- Template: `inputs/template.docx`
- Hồ sơ template: `template-profile.md`
- Policy template/phê duyệt: `template-policy.md`, `APPROVED`
- Mode thẩm quyền: `managed-manuscript`
- Kế hoạch nội dung: `content-plan.md`
- Bản copy đầu ra: `output/document-final.docx`

## Điều kiện tiên quyết

- Chỉ dùng bản copy trong artifact; không sửa input gốc.
- OfficeCLI 1.0.144; không dùng Python, python-docx, LibreOffice, Pandoc để ghi DOCX, ZIP/XML hay script dự án.
- Anchor `04C2E2D0` và `7FA7A178` phải query ra duy nhất trước batch; nếu không, REJECT và lập hồ sơ lại.
- Native equation phải được dùng cho các block `$$...$$`; Markdown importer bỏ chúng, nhưng đường native đã được kiểm chứng và dùng theo anchor.
- Vòng sửa chữa equation: truy vấn lại 10 `oMathPara`, sau đó dùng `officecli set` thủ công cho từng equation với công thức parser-compatible, loại bỏ token gây cảnh báo nhưng giữ nguyên ý nghĩa toán học; query/validate/screenshot lại sau batch.
- Bổ sung thử nghiệm native trên bản copy mới: `officecli add ... /body --type equation --prop mode=display --prop formula=...`, sau đó `query equation`, `validate` và screenshot. Chỉ ghi vào output nếu readback chứng minh equation native và có phương án đặt đúng vị trí.

## Các bất biến được bảo toàn

Section geometry/carrier, header/footer, front matter, field/TOC, bookmark, numbering/theme, media template và mọi nội dung ngoài hai zone.

## Inventory trước/sau bắt buộc

| Bề mặt policy sở hữu | Định danh/baseline trước | Trạng thái sau dự kiến | Query/so sánh độc lập |
|---|---|---|---|
| section | 2; A4; header refs | không đổi | `query section --json` |
| field/bookmark | 17 fields; bookmark template | không đổi | `query field/bookmark --json` |
| media | 1 picture, rId12 | không đổi | `query picture --json` |
| body | 61 paragraphs, 2 tables, 1 equation | source groups only | `view outline/text`, query components |

## Quyền sở hữu managed và trạng thái dự kiến sau khi dựng

| Zone/cấu trúc | Hành động của policy | Kiểm kê trước | Trạng thái dự kiến sau khi dựng | Điểm kiểm tra bằng chứng |
|---|---|---|---|---|
| `main-manuscript` | replace | template body từ GIỚI THIỆU đến trước TÀI LIỆU THAM KHẢO | nội dung source trước heading tham khảo | query anchor/outline/text |
| `references-source` | replace | heading/ref template cuối | heading source và phần source sau đó | query cuối body |

## Thẩm quyền sửa chữa độ trung thực

- Policy cho phép sửa định dạng vai trò có phạm vi: có.
- Số vòng lặp sửa chữa khác biệt tối đa cho mỗi vai trò/lớp vấn đề: 3.
- Môi trường xem bằng mắt và đường bàn giao: `officecli view ... screenshot --grid auto`; xem ảnh thực tế, nếu lỗi ghi `BLOCKED — VISUAL BACKEND`.

| Vai trò/lớp vấn đề | Exemplar template | Phạm vi mục tiêu đầu ra được phép | Kết quả có kiểu/thị giác dự kiến |
|---|---|---|---|
| heading/body | H1/H2/H3/body IDs trong profile | chỉ paragraph nhập trong managed zones | typed properties khớp exemplar |
| table/equation | tbl[2]/oMathPara[1] | thành phần native trong managed zones | hình dạng/mode khớp |

## Anchor

| Slot | Anchor | Phép kiểm phân giải | Có hiệu lực tới |
|---|---|---|---|
| `main-manuscript` start | `/body/p[@paraId=04C2E2D0]` | query paragraph, text `GIỚI THIỆU`, duy nhất | trước remove |
| `main-manuscript` end | `/body/p[@paraId=7FA7A178]` | query paragraph, text `TÀI LIỆU THAM KHẢO`, duy nhất | trước remove |

## Các pha sửa đổi theo thứ tự

| Pha | Ý định | Selector ổn định | Truy vấn lại sau đó? | Readback dự kiến |
|---:|---|---|---|---|
| 1 | copy/open output, baseline | file copy + queries | Có | inventory trước |
| 2 | replace managed body | anchors/managed range | Có | source outline/text |
| 3 | native special elements/typed repair | output IDs from query, not old indexes | Có | table/equation/paragraph properties |
| 4 | save/close and QA | output path | Có | validate/issues/section/fields/media |
| 5 | thử native equation có kiểm soát | `work/equation-rehearsal.docx` trước, rồi output nếu đạt | Có | equation count/mode/text và vị trí |

## Các batch OfficeCLI

```bash
officecli add output/document.docx /body --type markdown --prop src=inputs/content.md
officecli validate output/document.docx
officecli query output/document.docx section --json
officecli query output/document.docx field --json
officecli query output/document.docx bookmark --json
officecli query output/document.docx picture --json
```

Nếu importer không thể biểu diễn chính xác equation, dừng batch, ghi `UNSUPPORTED` cho thành phần đó và không phát hành bản làm phẳng.

## Quy tắc rollback/thử lại

Mỗi lần lỗi cấu trúc hoặc anchor không duy nhất: bỏ bản copy output, sửa kế hoạch/hồ sơ, rồi copy lại template. Không tái sử dụng chỉ số cũ sau thay đổi cấu trúc.

## Các vòng lặp sửa chữa

Theo `fidelity-delta.md`; tối đa ba vòng cho mỗi lớp heading/body/table/equation. Không sửa style dùng chung.

## Kết quả thực thi

Đã chạy đường native trên rehearsal và output. Đã dùng `officecli set` thủ công cho cả 10 `oMathPara` với công thức parser-compatible; output có 10 equation display, không còn paragraph literal `$$...$$`, `validate` passed. QA toàn tài liệu vẫn cần hoàn tất cho định dạng và thị giác.
