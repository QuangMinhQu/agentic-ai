# Nhật ký chạy

Đầu ra: `output/test_format_template_built.docx`
Cập nhật lần cuối: 2026-08-25

| Thứ tự/thời điểm | Hành động hoặc lệnh | Kết quả/ID | Cảnh báo, rollback, hoặc sai lệch |
|---|---|---|---|
| 1 | Kế hoạch nội dung và kế hoạch dựng | EXECUTED | Đã tạo artifact trước khi sửa |
| 2 | Copy template sang `output/test_format_template_built.docx` | EXECUTED | Template gốc không đổi |
| 3 | Query anchor `051169A1` và `37D21BE6` | EXECUTED | Mỗi anchor phân giải duy nhất trong thân tài liệu |
| 4 | Remove các paragraph/table tồn đọng theo thứ tự cuối về đầu | EXECUTED | Giữ lại heading/bookmark đầu và cuối; log lệnh tại `work/removal-log.txt` |
| 5 | `officecli add ... /body --type markdown --prop src=inputs/content/test_noidung.md --after /body/p[@paraId=051169A1]` | EXECUTED | Tạo native paragraphs/headings/tables; first generated H1 `7FB28FC1` được xoá để ánh xạ vào anchor template |
| 6 | Query lại outline/stats/section/field/bookmark và `officecli validate` | EXECUTED | Validate passed; section và 17 field giữ nguyên |
| 7 | `officecli view ... screenshot --grid auto --out output/final-contact.png --json` | EXECUTED | Đã xem contact sheet và các trang đại diện 1, 4, 8, 12 |

## Sai lệch so với kế hoạch dựng

Không có sai lệch thao tác. Giới hạn đã biết: Markdown importer giữ công thức `$$...$$` dưới dạng text literal; TOC/figure list được preserve theo strict-slot nên số trang/cache không được tái sinh.

## Các hành động thuộc quyền policy

| Cấu trúc | Hành động của policy | Bằng chứng trước/sau | Kết quả |
|---|---|---|---|
| Slot `main_body_after_cover` | strict-slot replace/insert | `work/output-anchor-before.json`, `work/output-anchor-after-removal.json`, `work/output-anchor-after-add.json`, `work/output-sections.json` | EXECUTED; anchor và section được bảo toàn |

## Các vòng lặp sửa chữa độ trung thực

| Vòng | Vai trò/vấn đề | Giả thuyết và các mục tiêu có phạm vi | Readback trước/sau | Kết quả thị giác | Giữ lại hay rollback |
|---:|---|---|---|---|---|
| 1 | Equation Markdown | Importer không có đường native equation đã thẩm định | Page 12 cho thấy text `$$...$$` | `UNSUPPORTED` native equation; không âm thầm biến đổi | Giữ nguyên text nguồn |
| 1 | TOC/figure list | Field và bookmark thuộc vùng preserved | 17 field còn lại; cache chưa tái sinh | Không có quyền refresh | Giữ nguyên template |
