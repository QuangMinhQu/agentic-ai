# Yêu cầu DOCX

Trạng thái: READY
Cập nhật lần cuối: 2026-08-25

## Yêu cầu gốc

@inputs/templates/test_format_template.docx @inputs/content/test_noidung.md thuc hien cho toi tao 1 file docx moi dua vao 2 input nay

## Đầu ra mong muốn

- Người đọc và mục đích: Tài liệu tiếng Việt theo bố cục của template luận văn/báo cáo.
- Mức độ trung thực nhắm tới: Bảo toàn hạ tầng và hình thức template trong phạm vi đã thẩm định; giữ nguyên toàn bộ nội dung nguồn.
- Đường dẫn đầu ra: `artifacts/test_format_template_build_20260825/output/test_noidung.docx`

## Đầu vào được phép dùng

- Template: `inputs/templates/test_format_template.docx`
- Policy sửa đổi template, nếu có: `artifacts/test_format_template_build_20260825/template-policy.md`
- Nội dung: `inputs/content/test_noidung.md`

## Chính sách về nội dung và tra cứu

- Được phép viết lại: không.
- Được phép bỏ bớt: không.
- Được phép tra cứu: không; chỉ dùng nội dung nguồn và template.

## Quyết định và điểm còn nhập nhằng

- Nội dung nguồn không có phần bìa, mục lục, danh mục hình hoặc kết luận riêng. Các phần template-only này được xử lý theo policy, không tự sinh văn xuôi.
- Các khối công thức display được đưa qua đường native `equation` khi payload tương thích; công thức inline cần được ghi nhận riêng nếu không có recipe placement đã thẩm định.

## Thẩm quyền sửa đổi

- Mode yêu cầu: managed-manuscript
- Người duyệt/chủ sở hữu policy: Người dùng, theo yêu cầu gốc ở trên.
- Cho phép tường minh với thao tác TOC/bookmark/media: bảo toàn header/footer, section carrier, theme, numbering, media và field; chỉ quản lý phần thân và text template nằm trong managed zone.
