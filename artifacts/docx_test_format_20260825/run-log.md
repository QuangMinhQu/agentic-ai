# Nhật ký chạy

Đầu ra: `output/component_figure_caption.docx`
Cập nhật lần cuối: 2026-08-25

| Thứ tự/thời điểm | Hành động hoặc lệnh | Kết quả/ID | Cảnh báo, rollback, hoặc sai lệch |
|---|---|---|---|
| 1 | Copy template → `work/rehearsal.docx` | SHA-256 template ghi trong request/profile | Template gốc không đổi |
| 2 | `officecli --version` | `1.0.144` | Không dùng engine khác |
| 3 | `officecli view/query/validate` trên rehearsal | 2 section, 1 picture, 1 equation, 17 field; validate passed | Template có nội dung tồn đọng và không có body slot rỗng |
| 4 | `officecli set ... picture` | 1 picture, alt mới, 14.0×7.2cm, relId mới | placement/readback đạt |
| 5 | `officecli set ... caption runs` | Field còn; caption readback `Figure .. ...` | Không đạt số `1`; không xoá field |
| 6 | `officecli set ... source-following paragraph` | Đoạn nguồn sau ảnh readback đúng | bookmarkEnd vẫn hiện trong paragraph query |
| 7 | `officecli validate rehearsal.docx --json` | PASS | Không có lỗi schema |
| 8 | `officecli view rehearsal.docx screenshot --grid auto --out work/rehearsal-contact-cleanup.png --json` | Screenshot tạo và đã xem | Contact sheet không thay thế xem full-size; ghi giới hạn |
| 9 | Copy rehearsal → `output/component_figure_caption.docx`; query/validate/issues/screenshot | Output tồn tại; validate PASS; screenshot tạo và đã xem | Output là artifact có ranh giới, không phải QA VERIFIED |

## Sai lệch so với kế hoạch dựng

Caption field hiển thị `..` thay vì `1`; full source body không được đưa vào vì strict-slot không cấp quyền và không có anchor body đã thẩm định. Sai lệch được ghi trong `fidelity-delta.md` và không được che giấu.

## Các hành động thuộc quyền policy

| Cấu trúc | Hành động của policy | Bằng chứng trước/sau | Kết quả |
|---|---|---|---|
| picture trong `figure_caption_01` | replace-from-input | picture query trước/sau | đạt |
| field/bookmark/TOC/section | preserve | field/section query; không refresh | bảo toàn theo phạm vi đã kiểm |

## Các vòng lặp sửa chữa độ trung thực

| Vòng | Vai trò/vấn đề | Giả thuyết và các mục tiêu có phạm vi | Readback trước/sau | Kết quả thị giác | Giữ lại hay rollback |
|---:|---|---|---|---|---|
| 1 | Caption text thừa từ exemplar | set r[5] rỗng để dọn text cũ, giữ field | caption không còn `bước xây dựng mô hình học máy`; field count vẫn 17 | đã xem rehearsal cleanup | giữ |
