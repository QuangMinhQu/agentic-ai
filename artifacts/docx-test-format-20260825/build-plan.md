# Kế hoạch dựng

Trạng thái: PLANNED
Đầu ra: `output/test_format_template_built.docx`
Template: `inputs/template.docx`
Hồ sơ: `template-profile.md`
Authority mode: `strict-slot`

## Bất biến bắt buộc

- Bảo toàn 2 section, hình học, section carrier, header/footer, cover, field/TOC, bookmark, numbering/theme, media, phương trình template và các bảng ngoài slot.
- Bảo toàn anchor đầu `/body/p[@paraId=051169A1]` và anchor cuối `/body/p[@paraId=37D21BE6]`.
- Không sửa style dùng chung toàn cục.

## Batch cấu trúc

1. Copy `inputs/template.docx` thành output.
2. Query lại hai anchor bằng `paraId`; nếu không duy nhất thì dừng.
3. Xoá từ cuối lên đầu các paragraph/table tồn đọng giữa hai anchor: `p[55]`, `p[54]`, `p[53]`, `/body/p[@paraId=409677A3]`, `/body/tbl[2]`, `/body/p[@paraId=4C9C80FE]`, `/body/p[@paraId=15D7D3CD]`, `/body/p[@paraId=450E8917]`, `/body/p[@paraId=114C20C7]`, `/body/p[@paraId=4A77C03D]`, `/body/p[@paraId=3B91656F]`, `/body/p[@paraId=05E2D782]`.
4. Query lại anchor và chèn `inputs/content.md` bằng `officecli add ... /body --type markdown --prop src=... --after <anchor đầu>`.
5. Query các paragraph mới; xoá đúng paragraph H1 đầu do importer tạo nếu nó trùng `CƠ SỞ LÝ THUYẾT`, giữ heading/bookmark template.
6. Query lại section/field/bookmark/table/outline/stats sau batch.

## Batch định dạng và QA

- Chỉ áp dụng định dạng có kiểu trên các paragraph mới trong slot nếu readback cho thấy delta so với exemplar; không sửa style toàn cục.
- Chạy `officecli validate`, `officecli view ... issues --json`, readback cấu trúc và render screenshot.
- Nếu có delta định dạng/thị giác trong slot, chuyển `REPAIRING`, ghi `fidelity-delta.md`, sửa có giới hạn rồi chạy lại gate bị ảnh hưởng.
- Save/close trước khi đọc output độc lập.

## Ranh giới không thực hiện

- Không refresh/regenerate TOC, bookmark, media hoặc equation native vì chưa có quyền và công thức đã thẩm định.
- Không dùng Pandoc để ghi DOCX, không dùng Python, LibreOffice, OOXML/ZIP hoặc script dự án.
