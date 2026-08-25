# Kế hoạch nội dung

Trạng thái: PLANNED
Nguồn bất khả xâm phạm: `inputs/content.md`.

## Phạm vi và chuẩn hoá

- Đọc trực tiếp Markdown gốc; không viết lại nội dung nguồn.
- Dùng OfficeCLI Markdown importer để tạo các phần tử Word native.
- Dòng heading đầu tiên `# CƠ SỞ LÝ THUYẾT` được ánh xạ vào heading `CƠ SỞ LÝ THUYẾT` đã có trong template để tránh tạo heading trùng; đây là ánh xạ slot, không phải bỏ nội dung.
- Các biểu thức `$$...$$` được giữ nguyên như text nhìn thấy nếu importer không tạo native equation. Đây là giới hạn hỗ trợ đã ghi rõ, không tuyên bố equation native.
- Không có ảnh nguồn hợp lệ trong Markdown; dòng hình `[Hình ...]` được giữ như text theo hành vi importer, không tự tạo media.

## Nhóm nội dung và slot

| Nhóm | Phạm vi nguồn | Slot chính | Thành phần | Quyết định |
|---|---|---|---|---|
| Thân bản thảo | Từ heading đầu `CƠ SỞ LÝ THUYẾT` đến hết file | `main_body_after_cover` | H1/H2/H3, paragraph, GFM tables, text equation | Chèn native bằng OfficeCLI; heading đầu ánh xạ vào anchor template |
| Phương trình | Các khối `$$...$$` | `main_body_after_cover` | Text công thức | `SUPPORTED WITH REVIEW`; không biến đổi âm thầm thành equation |
| Hình/caption | `[Hình ...]` | `main_body_after_cover` | Paragraph text | `SUPPORTED WITH REVIEW`; không có media relationship |

## Độ phủ

- Tất cả nhóm nhìn thấy được trong Markdown đều có một slot hoặc ngoại lệ nêu trên.
- Không tạo nội dung giới thiệu, kết luận hoặc tài liệu tham khảo mới vì nguồn không có các phần đó; giữ các vùng template tương ứng theo hồ sơ.
- Không sửa TOC/field/bookmark/media/header/footer/section/table template ngoài slot.
