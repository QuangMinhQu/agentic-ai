# Yêu cầu DOCX

Trạng thái: READY
Cập nhật lần cuối: 2026-08-25

## Yêu cầu gốc

Thực hiện tạo một file DOCX mới dựa vào `inputs/templates/test_format_template.docx` và `inputs/content/component_figure_caption.md`.

## Đầu ra mong muốn

- Người đọc và mục đích: kiểm thử component ảnh–caption trong template báo cáo.
- Mức độ trung thực nhắm tới: giữ nguyên hạ tầng template; đưa đầy đủ nội dung nguồn, ảnh, caption hiển thị và alt text.
- Đường dẫn đầu ra: `artifacts/docx_test_format_20260825/output/component_figure_caption.docx`

## Đầu vào được phép dùng

- Template: `inputs/templates/test_format_template.docx`
- Policy sửa đổi template, nếu có: none
- Nội dung: `inputs/content/component_figure_caption.md`
- Asset nguồn: `inputs/assets/computer-vision-workflow.png`

## Chính sách về nội dung và tra cứu

- Được phép viết lại: không.
- Được phép bỏ bớt: không.
- Được phép tra cứu: không.

## Quyết định và điểm còn nhập nhằng

- Template đã có nội dung và có component ảnh–caption, nhưng không có slot rỗng được đánh dấu riêng. Chỉ dùng `strict-slot`; không xoá hoặc tái sinh field, bookmark, TOC, header/footer hay section.
- Caption nguồn được ánh xạ vào caption exemplar hiện hữu bằng cách giữ `STYLEREF` và `SEQ` field, chỉ thay text hiển thị ở các run sở hữu nội dung caption.

## Thẩm quyền sửa đổi

- Mode yêu cầu: strict-slot
- Người duyệt/chủ sở hữu policy: strict-slot mặc định theo yêu cầu này
- Cho phép tường minh với thao tác TOC/bookmark/media: thay media nguồn trong slot ảnh–caption; bảo toàn field/bookmark và media ngoài slot.
