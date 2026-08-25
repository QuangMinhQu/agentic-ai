# Báo cáo QA DOCX V3

Verdict tổng: `SUPPORTED WITH REVIEW`
Tuyên bố: `NOT QA VERIFIED` cho mức bàn giao hình thức đầy đủ; file đầu ra đã được lưu và đã xem render.
Đầu ra: `output/test_format_template_built.docx`

## Gate 0 — Phạm vi và toàn vẹn nội dung

Kết quả: PASS có giới hạn.

- Dùng đúng template và Markdown trong `inputs/`.
- Template gốc và Markdown gốc không bị sửa.
- Output readback có 145 paragraph, 10 bảng, 1 equation template và toàn bộ các heading chính của Markdown.
- Không còn placeholder `Nội dung...` trong slot chính.
- Giới hạn: công thức Markdown được importer giữ dưới dạng text literal.

## Gate 1 — Điều kiện tiên quyết

Kết quả: PASS.

- Hồ sơ đúng template, OfficeCLI `1.0.144`, mode `strict-slot`.
- Anchor đầu `051169A1` và cuối `37D21BE6` được query lại và giữ nguyên.
- Không dùng policy mở rộng, raw OOXML, Python, LibreOffice hoặc Pandoc để ghi DOCX.

## Gate 2 — Toàn vẹn thực thi

Kết quả: PASS.

- Output là bản copy của template.
- Các thao tác khớp `build-plan.md`.
- Đã save và close resident document.

## Gate 3 — Schema và issue

Kết quả: PASS với cảnh báo template.

- `officecli validate`: `Validation passed: no errors found.`
- `issues.json` báo 108 issue mức style/empty paragraph kế thừa; không có lỗi schema nghiêm trọng quan sát được.

## Gate 4 — Tuân thủ policy cấu trúc

Kết quả: PASS cho bề mặt bảo toàn đã kiểm tra.

- Hai section, hình học, header/footer reference và 17 field giữ nguyên theo `output-sections.json` và `output-fields.json`.
- Cover và các bảng template ngoài slot không bị thay đổi chủ ý.
- TOC/figure list được preserve, không refresh; vì vậy cache số trang có thể không phản ánh bản thảo mới.

## Gate 5 — Cấu trúc ngữ nghĩa

Kết quả: PASS có giới hạn.

- Outline giữ được H1/H2/H3 và các bảng Markdown được tạo native.
- Heading đầu nguồn được ánh xạ vào heading template để bảo toàn bookmark.
- Hình `[Hình ...]` không tạo relationship ảnh; được giữ như text theo giới hạn importer.

## Gate 6 — Readback định dạng

Kết quả: SUPPORTED WITH REVIEW.

- Readback cho thấy nội dung body dùng Times New Roman và heading hierarchy được nhận diện.
- Bảng Markdown hiển thị được và đã kiểm tra trên trang đại diện.
- Công thức `$$...$$` hiển thị literal, không phải native equation; không được tuyên bố hỗ trợ equation đầy đủ.

## Gate 7 — Soi bằng mắt

Kết quả: PASS cho render đã xem, nhưng không đủ để nâng lên `QA VERIFIED` do các giới hạn nêu trên.

- Đã chạy đúng lệnh screenshot với `--grid auto` và đã xem `output/final-contact.png`.
- Đã xem các trang đại diện `output/page-1.png`, `page-4.png`, `page-8.png`, `page-12.png`.
- Quan sát: cover/figure list giữ bố cục; body xuống dòng và bảng đọc được; công thức literal là sai lệch đã ghi trong `fidelity-delta.md`.

## Kết luận bàn giao

- File đã tạo: `output/test_format_template_built.docx`.
- Mức kết luận trung thực: `SUPPORTED WITH REVIEW`.
- Không gắn `QA VERIFIED` hoặc `FORMALLY VERIFIED` vì native equation chưa được thẩm định và TOC/figure list chưa được tái sinh.
