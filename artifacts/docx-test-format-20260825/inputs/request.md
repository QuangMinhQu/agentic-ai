# Yêu cầu DOCX

Trạng thái: READY
Cập nhật lần cuối: 2026-08-25

## Yêu cầu gốc

@inputs/templates/test_format_template.docx @inputs/content/test_noidung.md thuc hien cho toi tao 1 file docx moi dua vao 2 input nay

## Đầu ra mong muốn

- Người đọc và mục đích: Tạo một tài liệu DOCX mới từ template và nội dung Markdown được cung cấp.
- Mức độ trung thực nhắm tới: Bảo toàn tối đa cấu trúc và định dạng của template trong phạm vi được OfficeCLI và hồ sơ template chứng minh.
- Đường dẫn đầu ra: `artifacts/docx-test-format-20260825/output/test_format_template_built.docx`

## Đầu vào được phép dùng

- Template: `inputs/templates/test_format_template.docx`
- Policy sửa đổi template, nếu có: Chưa có; chỉ sử dụng `strict-slot` nếu hồ sơ chứng minh được slot an toàn.
- Nội dung, nếu đã biết: `inputs/content/test_noidung.md`

## Chính sách về nội dung và tra cứu

- Được phép viết lại: không.
- Được phép bỏ bớt: không.
- Được phép tra cứu: không; chỉ sử dụng nội dung Markdown đã cung cấp.

## Quyết định và điểm còn nhập nhằng

- Chỉ thay đổi vùng nội dung có anchor và quyền sở hữu được hồ sơ template chứng minh.
- Không tự ý xoá hoặc sửa header/footer, section carrier, field, bookmark, media, theme, numbering hoặc nội dung template ngoài slot.

## Thẩm quyền sửa đổi

- Mode yêu cầu: strict-slot
- Người duyệt/chủ sở hữu policy: Người yêu cầu trong phiên này; chưa mở rộng ngoài strict-slot.
- Cho phép tường minh với thao tác TOC/bookmark/media: Không; preserve.
