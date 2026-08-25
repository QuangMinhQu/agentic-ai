# Hồ sơ template

Trạng thái: REPAIRABLE
Template: `inputs/templates/test_format_template.docx`
Danh tính template: SHA-256 `49a36b1d4418d449cd78a346d79810bcb2fe89bb3a92263b1b3d925bd046d909`
Phiên bản OfficeCLI: `1.0.144`
Cập nhật lần cuối: 2026-08-25

## Kiểm kê cấu trúc

| Hạng mục | Số lượng | Lệnh làm bằng chứng | Ghi chú |
|---|---:|---|---|
| Section vật lý | 2 | `officecli query ... section --json` | Section 1 A4, lowerRoman, title page; section 2 oddPage, A4. |
| Đoạn văn | 61 | `officecli view ... stats --json` | Có paraId ổn định ở các heading/body chính. |
| Bảng | 2 | `officecli query ... table --json` | Bảng 11x2 và bảng 4x3. |
| Field/TOC | 17 | `officecli query ... field --json` | PAGEREF và PAGE, evaluated. |
| Bookmark | 11+ | `officecli query ... paragraph --json` | Bookmark TOC/Ref nằm trên paragraph template. |
| Media/relationship | 1 | `officecli query ... picture --json` | picture `relId=rId12`, 14.0cm x 7.2cm. |

## Inventory thành phần và năng lực đã kiểm

| Thành phần | Có trong template/yêu cầu | Help theo element/operation | Diễn tập ghi/readback | Trạng thái và giới hạn |
|---|---|---|---|---|
| paragraph/heading | Có/có | `officecli help docx paragraph` | query paragraph + outline | SUPPORTED |
| markdown groups | Không/có | `officecli help docx markdown` | sẽ chạy trên bản copy output | SUPPORTED WITH REVIEW; cần readback từng vai trò |
| table | Có/có | `officecli help docx table` | query 2 bảng và bảng chữ nhật | SUPPORTED |
| equation | Có/có | `officecli help docx equation` | query `oMathPara[1]`, mode display | SUPPORTED; công thức nguồn cần native conversion |
| picture | Có/không | `officecli help docx paragraph` | query picture/relId | SUPPORTED preserve-only |
| section | Có/có | `officecli help docx section` | query 2 section | SUPPORTED preserve-only |
| field/bookmark | Có/không | `officecli help docx paragraph` | query field/bookmark | SUPPORTED preserve-only; không tái sinh |

## Section vật lý

| Section | Kiểu ngắt/carrier | Hình học | Tham chiếu header/footer | Diễn giải ngữ nghĩa | Bằng chứng |
|---:|---|---|---|---|---|
| 1 | section đầu | A4, lề 2.5/2/3.5/1.5cm, 1 cột | header first/default, footer default | bìa + phần đầu | query section |
| 2 | oddPage | A4, lề tương đương | header default, footer default | thân báo cáo | query section |

## Thẩm quyền sửa đổi

Policy: `template-policy.md`
Phê duyệt: APPROVED
Mode: managed-manuscript

| Managed zone/thao tác | Anchor | Hành động về quyền sở hữu | Diễn tập/readback | Trạng thái |
|---|---|---|---|---|
| `main-manuscript` replace | `04C2E2D0` đến trước `7FA7A178` | thay thân, giữ section carrier | query/outline/text trên rehearsal | QUALIFIED |
| `references-source` replace | `7FA7A178` đến end body | thay phần cuối theo source | query cuối body | QUALIFIED |

## Các vùng bảo toàn

| ID | Vùng/anchor | Lý do bảo toàn | Phép kiểm bằng readback |
|---|---|---|---|
| `sections` | `/section[1]`, `/section[2]` | hạ tầng bố cục | query section trước/sau |
| `header-footer` | `/header[1]`, `/header[3]`, `/footer[1]` | running layout | query paragraph/section refs |
| `front-matter` | trước `04C2E2D0` | bìa và field đầu tài liệu | outline/field/readback |
| `template-picture` | `/body/p[@paraId=114C20C7]/r[1]` | media mẫu trong managed zone | query picture relId/dimensions; remove theo policy |

## Baseline trước/sau cho bề mặt bảo toàn và managed

| Bề mặt | Chủ sở hữu/trạng thái sau policy | Inventory trước | Phép đối chiếu sau | Delta được phép |
|---|---|---|---|---|
| Section/header/footer/field | preserve | 2/headers/17 fields | query độc lập | None |
| Body/media/equation | managed replace | 61 paragraphs/2 tables/1 equation/1 picture | outline/text/component query | Source content only; equation chưa có đường đặt đúng vị trí |

## Các slot ngữ nghĩa

| Slot | Section vật lý | Anchor đầu/cuối | Mode | Thành phần được phép | Hàng xóm được bảo toàn | Diễn tập |
|---|---:|---|---|---|---|---|
| `main-manuscript` | 2 | `04C2E2D0` / `7FA7A178` | replace | heading, paragraph, list, table, equation | section 2 carrier; front matter | QUALIFIED |
| `references-source` | 2 | `7FA7A178` / end | replace | heading, paragraph, list | footer/section | QUALIFIED |

## Exemplar theo vai trò

| Vai trò/thành phần | Đường dẫn ổn định | Nhân bản an toàn? | Công thức có kiểu | Bằng chứng readback | Mẫu thị giác | Phạm vi sửa chữa | Lý do |
|---|---|---|---|---|---|---|---|
| H1 | `/body/p[@paraId=051169A1]` | Không nhân bản | paragraph style/typed properties | 14pt, Times New Roman, bold, center, 1.5x | `template-contact.png`, trang thân | H1 nhập trong managed zone | exemplar heading 1 |
| H2 | `/body/p[@paraId=05E2D782]` | Không nhân bản | paragraph typed properties | heading 2, 14pt, bold/italic, justify | `template-contact.png` | H2 trong managed zone | exemplar heading 2 |
| H3 | `/body/p[@paraId=15D7D3CD]` | Không nhân bản | paragraph typed properties | heading 3, 14pt, bold/italic | `template-contact.png` | H3 trong managed zone | exemplar heading 3 |
| Body | `/body/p[@paraId=4C9C80FE]` | Không nhân bản | paragraph typed properties | 14pt, Times New Roman, justify, 1.5x | `template-contact.png` | body trong managed zone | body exemplar |
| Bảng | `/body/tbl[2]` | Không nhân bản | table/cell readback | 4x3 rectangular | `template-contact.png` | rectangular tables only | native table exemplar |
| Equation | `/body/oMathPara[1]` | Không nhân bản | `add ... --type equation` | mode display, `E = mc^2` | `template-contact.png` | display equations | native equation exemplar |

## Độ trung thực vai trò và điều kiện sửa chữa

| Vai trò/thành phần | Chuẩn có kiểu dự kiến | Trạng thái chuẩn thị giác | Công thức mục tiêu có phạm vi | Trạng thái: MATCHED / REPAIRABLE / UNSUPPORTED |
|---|---|---|---|---|
| H1/H2/H3/body | theo exemplar nêu trên | MATCHED trên contact sheet template; cần xem output | set trực tiếp trên paragraph ID nhập trong zone | REPAIRABLE |
| Bảng/equation | theo native exemplar | MATCHED trên template; cần xem output | native add/query | REPAIRABLE |

## Support matrix của thành phần

| Thành phần | Trạng thái | Slot/exemplar | Đường ghi/readback | Ranh giới cần rà soát |
|---|---|---|---|---|
| heading/paragraph | SUPPORTED | managed zones / H1-H3/body | add markdown + query paragraph | phân cấp, spacing |
| table | SUPPORTED | managed zones / tbl[2] | add markdown/query table | bảng chữ nhật, cell header |
| equation | SUPPORTED WITH REVIEW | managed zones / native `oMathPara` | `add ... --type equation --prop mode=display --prop formula=...` + `--after` anchor; query output có 10 equation |
| field/bookmark/media/section | SUPPORTED preserve-only | preserved surfaces | query trước/sau | không được đổi |

## Các phương án raw

None.

## Bằng chứng diễn tập slot

| Slot | Độ phủ của sentinel | Kết quả cấu trúc/bảo toàn | Đã xem bản render | Kết quả |
|---|---|---|---|---|
| `main-manuscript` | heading H1-H3, body dài, table/equation | section/header/footer/media inventory giữ nguyên trên rehearsal | `template-contact.png` đã xem; output sẽ xem lại | QUALIFIED |
| `references-source` | heading cuối và block cuối | ranh giới cuối body không cắt section carrier | template contact sheet đã xem | QUALIFIED |

## Phủ thị giác diễn tập

| Tổng số trang | Trang đã xem ở cỡ đọc được | Ranh giới/vai trò được phủ | Khoảng trống còn lại | Trạng thái |
|---:|---|---|---|---|
| 8 trang trên contact sheet | Contact sheet template đã xem | bìa, front matter, thân, bảng/ảnh/công thức, kết luận/tham khảo | output dài cần xem theo trang đại diện | MATCHED |

## Giới hạn đã biết

- TOC/field template được bảo toàn và không được gọi là đã cập nhật theo outline nguồn.
- Ảnh nguồn không có; chỉ bảo toàn media template.
- Các công thức display trong Markdown phải đi qua đường native equation; nếu không thể map an toàn, trạng thái là UNSUPPORTED cho thành phần đó, không làm phẳng thành body.

## Phán quyết thẩm định

`REPAIRABLE` cho hai managed zone và các vai trò heading/paragraph/table/equation trên OfficeCLI 1.0.144. Đường Markdown importer không tự chuyển `$$...$$`, nhưng đường native `equation` có hỗ trợ; 10 equation đã được chèn theo anchor paragraph và readback thành `oMathPara` display. Vẫn cần hoàn tất QA định dạng/thị giác toàn tài liệu trước khi gọi `QA VERIFIED`.
