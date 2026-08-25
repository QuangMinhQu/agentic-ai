# Báo cáo QA

Đầu ra: `../output/document-final.docx`
Cập nhật lần cuối: 2026-08-25

| Gate | Trạng thái | Lệnh làm bằng chứng/lượt rà soát | Kết quả và các lần sửa |
|---:|---|---|---|
| 0 Phạm vi và toàn vẹn nội dung | PASS WITH REVIEW | `view outline`, `query equation`, paragraph search | Heading/bảng có mặt; 10 equation display native; không còn paragraph literal `$$`. |
| 1 Năng lực và điều kiện tiên quyết | PASS | profile/policy/build-plan + rehearsal | Native equation route đã diễn tập, 10/10 readback. |
| 2 Toàn vẹn thực thi | PASS | copy + run-log | Output là bản copy; input không đổi. |
| 3 Schema và issue | PASS WITH WARNINGS | `officecli validate`; `view ... issues --json` | validate passed; 107 cảnh báo. |
| 4 Tuân thủ policy về cấu trúc | PASS WITH REVIEW | query section/field/equation | Section/field giữ; equation native được thêm trong managed zone. |
| 5 Cấu trúc ngữ nghĩa | PASS WITH REVIEW | `view outline --max-lines 200`, query equation | 11 heading, 10 bảng và 10 equation đúng thứ tự anchor; cần rà soát page break cuối. |
| 6 Readback định dạng | NOT RUN | query paragraph/table | Chưa sửa warning indent vì thiếu công thức phạm vi. |
| 7 Soi bằng mắt | NOT RUN | screenshot contact sheet đã tạo và xem | Chưa xem mọi trang ở cỡ đọc được. |
| 8 Tuyên bố bàn giao | NOT RUN | tổng hợp Gate 0–7 | Chưa hoàn tất Gate 6–7 toàn tài liệu; không gọi QA VERIFIED. |

## Tuyên bố bàn giao

`NOT RUN`

## Giới hạn và các phép biến đổi

- Không viết lại hoặc tra cứu nội dung.
- Markdown importer tạo paragraph/heading/list/table nhưng không tự chuyển block `$$...$$`; native equation đã được chèn riêng bằng OfficeCLI.
- Link/image nguồn không được chuyển thành relationship theo giới hạn OfficeCLI đã đọc.

## Độ phủ nội dung và thị giác

| Hạng mục | Bằng chứng |
|---|---|
| Heading/khối nguồn | outline output 11 heading; query output 10 native equation |
| Placeholder | placeholder thân chính đã xoá |
| Tổng số trang và trang đã xem ở cỡ đọc được | NOT RUN; chỉ xem contact sheet |
| Khoảng trống chưa được xem | các trang không nằm trong danh sách trang đại diện |

## Delta độ trung thực và vòng lặp sửa chữa

Sổ ghi: `fidelity-delta.md`

| Vai trò/vấn đề | Delta ban đầu | Các vòng sửa chữa | Trạng thái cuối | Kết quả |
|---|---|---:|---|---|
| Equation | importer bỏ block; parser cảnh báo một số token | 2 | MATCHED cấu trúc/parser; visual representative | PASS WITH REVIEW |
| Body indent | warning F21–F107 | 0 | REPAIRABLE | NOT RUN |

## Dữ kiện của đầu ra

- Số section: 2; số trang render đầy đủ chưa thống kê vét cạn.
- Trạng thái xem bằng mắt: contact sheet và các trang đại diện đã xem; QA đầy đủ NOT RUN.
- Template gốc không đổi: có.
- Nội dung gốc không đổi: có.
