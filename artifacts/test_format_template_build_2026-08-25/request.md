# Yêu cầu DOCX

Trạng thái: READY
Cập nhật lần cuối: 2026-08-25

## Yêu cầu gốc

@inputs/templates/test_format_template.docx @inputs/content/test_noidung.md thuc hien cho toi tao 1 file docx moi dua vao 2 input nay

## Đầu ra mong muốn

- Người đọc và mục đích: Tạo một báo cáo DOCX mới từ template và nội dung Markdown được cung cấp.
- Mức độ trung thực nhắm tới: Bảo toàn hạ tầng và định dạng vai trò của template trong phạm vi policy đã khai báo; bảo toàn nguyên văn nội dung nguồn.
- Đường dẫn đầu ra: `artifacts/test_format_template_build_2026-08-25/output/document-final.docx`

## Đầu vào được phép dùng

- Template: `inputs/templates/test_format_template.docx`
- Policy sửa đổi template, nếu có: `template-policy.md`
- Nội dung, nếu đã biết: `inputs/content/test_noidung.md`

## Chính sách về nội dung và tra cứu

- Được phép viết lại: không.
- Được phép bỏ bớt: không; chỉ xử lý các phần template được policy phân loại là remove.
- Được phép tra cứu: không; không tra cứu ngoài các input.

## Quyết định và điểm còn nhập nhằng

- Nội dung nguồn có phần thân dài, các bảng pipe và công thức LaTeX display; giữ nguyên ngữ nghĩa và ghi riêng mọi giới hạn importer.
- Template có sẵn nội dung mẫu, TOC/field, media, section và header/footer; không xoá các bề mặt bảo toàn ngoài managed zone.

## Thẩm quyền sửa đổi

- Mode yêu cầu: managed-manuscript
- Người duyệt/chủ sở hữu policy: yêu cầu trực tiếp của người dùng, 2026-08-25
- Cho phép tường minh với thao tác TOC/bookmark/media: preserve; không tái sinh hoặc xoá nếu chưa có đường native đã diễn tập.
