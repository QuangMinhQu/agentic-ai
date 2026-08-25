# Nhật ký delta độ trung thực

## Trạng thái

`REPAIRING` trong rehearsal, sau đó dừng với `UNSUPPORTED` vì thiếu thẩm quyền xử lý field và thiếu body slot.

| Vai trò/mục tiêu | Exemplar template và chuẩn có kiểu | Readback/quan sát thị giác của đầu ra | Delta và lý do | Sửa chữa có phạm vi | Vòng | Kết quả |
|---|---|---|---|---|---:|---|
| Picture | inline, 14.0cm × 7.2cm, alt text | query: 1 picture, 14.0×7.2cm, alt đúng; render thấy ảnh | Không có delta đáng kể | Không cần | 0 | MATCHED |
| Caption | italic, center, 14pt, 1.2x; nguồn yêu cầu `Figure 1.` | paragraph query giữ `STYLEREF 1 \s` và `SEQ Hình`; visible text `Figure .. ...` | field cache/numbering không cho kết quả `1` trong slot hiện hữu | Không được xoá/thay field dưới strict-slot; không có recipe native an toàn đã diễn tập | 1 | REPAIRABLE → UNSUPPORTED |
| Full Markdown body | heading/body theo cây nguồn | output chưa có đủ H1, Purpose, Vision Workflow theo đúng mapping | template không có slot body riêng; strict-slot không cho xoá manuscript tồn đọng | cần template-policy `APPROVED` hoặc slot body được thẩm định | 0 | UNSUPPORTED |

Không áp dụng sửa style dùng chung hoặc raw/OOXML. Bản output được giữ lại để điều tra và bàn giao ranh giới.
