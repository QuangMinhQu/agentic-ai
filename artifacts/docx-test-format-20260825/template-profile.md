# Hồ sơ template DOCX

Trạng thái hồ sơ: QUALIFIED
Verdict phạm vi: `QUALIFIED` cho slot `main_body_after_cover`; các bề mặt khác là `preserved`.
Ngày lập: 2026-08-25

## Danh tính và bằng chứng tiếp nhận

- Template gốc: `inputs/templates/test_format_template.docx`
- Bản sao diễn tập: `work/rehearsal.docx`
- SHA-256: xem `inputs/template.sha256`.
- OfficeCLI: xem `inputs/officecli-version.txt`; phiên bản quan sát được là `1.0.144`.
- Nội dung đầu vào: `inputs/content.md`.
- Yêu cầu: `inputs/request.md`.

## Kiểm kê cấu trúc

- Outline: `work/outline.txt`.
- Template có 2 section vật lý, 61 paragraph, 2 bảng, 1 hình ảnh và 1 phương trình.
- Section 1: `/section[1]`, A4, lề trên 2.5 cm, dưới 2 cm, trái 3.5 cm, phải 1.5 cm, đánh số `lowerRoman`, `titlePage=true`, header mặc định `/header[2]`, header trang đầu `/header[1]`, footer `/footer[1]`.
- Section 2: `/section[2]`, `oddPage`, A4, lề tương đương, header mặc định `/header[3]`; carrier và hình học phải được bảo toàn.
- Field: 17 field, gồm TOC và `PAGEREF`; bằng chứng: `work/fields.json`.
- Bookmark: query độc lập trả về 0 kết quả ở cấp selector bookmark; các bookmark nội tại của heading được quan sát trong readback paragraph, ví dụ `_Toc229985278` trên `/body/p[@paraId=051169A1]`. Không được xoá hoặc tái sinh chúng trong slot.
- Media: 1 hình ảnh; phương trình: 1; bảo toàn.
- Bảng: `/body/tbl[1]` là 11x2, `/body/tbl[2]` là 4x3; bảo toàn vì không có quyền managed cho bảng.

## Thẩm quyền

Mode: `strict-slot`.

- `preserved`: cover, phần đầu tài liệu, TOC/field, bookmark, header/footer, section carrier và hình học, numbering/theme/style dùng chung, media, phương trình, hai bảng, `GIỚI THIỆU`, `KẾT LUẬN`, `TÀI LIỆU THAM KHẢO`.
- `managed`: chỉ nội dung thân bài nằm giữa heading `CƠ SỞ LÝ THUYẾT` và heading `KẾT LUẬN`, với thao tác thay thế có ranh giới.
- Không có quyền với TOC, bookmark, media, header/footer, section hoặc style dùng chung.

## Slot ngữ nghĩa

### `main_body_after_cover`

- Section: `/section[2]`.
- Anchor đầu: `/body/p[@paraId=051169A1]`, text nguyên văn `CƠ SỞ LÝ THUYẾT`, có bookmark `_Toc229985278`; heading này là carrier được bảo toàn. Nội dung nguồn có heading cùng nghĩa; builder phải ánh xạ heading nguồn vào exemplar này, không tạo heading trùng.
- Anchor cuối: `/body/p[@paraId=37D21BE6]`, text nguyên văn `KẾT LUẬN`, có bookmark `_Toc229985285`; heading này và phần sau được bảo toàn.
- Operation: thay thế phần tử nằm sau heading đầu và trước heading cuối; không xoá hai anchor.
- Components: heading cấp 2 và cấp 3, paragraph, bảng, equation dạng text Markdown được OfficeCLI hỗ trợ.
- Exemplar H1: `/body/p[@paraId=051169A1]`, `Heading1`, Times New Roman 14 pt, đậm, căn giữa, line spacing 1.5x.
- Exemplar H2: `/body/p[@paraId=... ]` trong `work/exemplar-h2.json`; readback template cho vai trò TOC không được dùng thay cho H2 thân bài. Builder phải query lại exemplar thân bài theo `style=Heading2` trước khi ghi.
- Exemplar H3: `work/exemplar-h3.json`; chỉ dùng để đối chiếu cấu trúc, không sửa style dùng chung.
- Exemplar body: paragraph `Normal_style` trong vùng thân bài; template readback ghi Times New Roman 14 pt, căn đều, spaceBefore 4 pt, line spacing 1.5x.
- Hàng xóm bảo toàn: section carrier, heading đầu, heading cuối, header/footer, TOC/field, bảng/hình/phương trình ngoài slot.

## Diễn tập và support matrix

- Đã chạy `officecli view ... outline`, `stats --json`, query section/paragraph/table/field/bookmark; bằng chứng nằm trong `work/`.
- Đã chạy `officecli help docx`, `officecli help docx markdown`, `officecli help docx paragraph`, `officecli help set`, `officecli help add`, `officecli help remove`, và `officecli help get` trước khi dựa vào thao tác.
- Đã render template bằng `officecli view work/rehearsal.docx screenshot --grid auto --out work/template-contact.png --json` và đã xem `work/template-contact.png`; trạng thái hình ảnh template: `MATCHED`.
- Đường ghi được hỗ trợ: `officecli add <file> /body --type markdown --prop src=<markdown>`; đây là add-only và tạo native Word elements.
- Đường readback: query paragraph/table/field/bookmark/section, `validate`, outline, stats.
- Slot body dài: `SUPPORTED WITH REVIEW`; cần builder kiểm tra phân trang và cập nhật TOC/field mà không phá bookmark.
- Tính năng equation `$...$` trong Markdown không được OfficeCLI markdown hỗ trợ như equation native; nội dung công thức được giữ nguyên dưới dạng text nếu builder không có công thức OfficeCLI đã thẩm định. Không được tuyên bố `FORMALLY VERIFIED` cho công thức.

## Ranh giới hỗ trợ

- `QUALIFIED`: thay thế nội dung native trong slot đã nêu, với anchor ổn định và readback sau mỗi batch.
- `REPAIRABLE`: khác biệt cục bộ về giãn dòng, phân trang hoặc bảng sau render, nếu vẫn nằm trong slot và có công thức sửa giới hạn.
- `UNSUPPORTED`: xoá/sửa cover, TOC, bookmark, header/footer, section, media, bảng template hoặc style dùng chung; giữ nguyên mọi nội dung nguồn không có đường OfficeCLI đã thẩm định.

## Bằng chứng

- `work/outline.txt`
- `work/stats.json`
- `work/sections.json`
- `work/paragraphs.json`
- `work/tables.json`
- `work/fields.json`
- `work/bookmarks.json`
- `work/template-contact.png`
- `work/template-screenshot.json`
